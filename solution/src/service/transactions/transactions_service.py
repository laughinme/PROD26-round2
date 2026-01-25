from datetime import datetime, UTC
from uuid import UUID, uuid4
from pydantic import ValidationError as PydanticValidationError

from database.relational_db import (
    FraudRulesInterface,
    Transaction,
    TransactionInterface,
    UoW,
    UserInterface,
    User,
)
from domain.errors import ApiError, AppError, ErrorCode, FieldError, predicament, obtain_code
from domain.transactions import (
    FraudRuleEvaluationResult,
    TransactionCreateRequest,
    TransactionDecision,
    TransactionStatus,
    TransactionModel,
    TransactionBatchCreateRequest,
    TransactionBatchResult,
    TransactionBatchResultItem,
    EvaluateContext
)
from domain.statistics import normalize_dates
from domain.users import UserRole
from dsl import evaluate_expression


class TransactionService:
    def __init__(
        self,
        uow: UoW,
        transaction_repo: TransactionInterface,
        user_repo: UserInterface,
        fr_repo: FraudRulesInterface,
    ):
        self.uow = uow
        self.transaction_repo = transaction_repo
        self.user_repo = user_repo
        self.fr_repo = fr_repo

    async def create_transaction(
        self,
        payload: TransactionCreateRequest,
        user: User,
    ) -> TransactionDecision:
        target_user = user
        if user.role == UserRole.USER:
            if payload.user_id != user.id:
                raise AppError("You can only create transactions for yourself", status_code=403)
            target_user = user
        else:
            target_user = await self.user_repo.get_by_id(payload.user_id)
            if target_user is None:
                raise AppError(
                    "User not found",
                    status_code=404,
                    details={"userId": str(payload.user_id)},
                )
        
        if not target_user.is_active:
            raise AppError("User is inactive", status_code=403)
        
        rules = await self.fr_repo.list_active()

        rule_results: list[FraudRuleEvaluationResult] = []
        matched_any = False

        for rule in rules:
            
            matched = evaluate_expression(rule.dsl_expression, EvaluateContext(transaction=payload.model_dump(by_alias=True), user=target_user))
            
            if matched:
                matched_any = True
                description = "Rule matched"
            else:
                description = "Rule did not match or its validation failed"
                
            rule_results.append(
                FraudRuleEvaluationResult(
                    ruleId=rule.id,
                    ruleName=rule.name,
                    priority=rule.priority,
                    matched=matched,
                    description=description,
                )
            )

        status = TransactionStatus.DECLINED if matched_any else TransactionStatus.APPROVED
        is_fraud = matched_any

        location_data = None
        if payload.location is not None:
            location_data = payload.location.model_dump(mode="json", exclude_none=True)

        transaction = Transaction(
            user_id=target_user.id,
            amount=payload.amount,
            currency=payload.currency,
            status=status,
            merchant_id=payload.merchant_id,
            merchant_category_code=payload.merchant_category_code,
            timestamp=payload.timestamp,
            ip_address=payload.ip_address,
            device_id=payload.device_id,
            channel=payload.channel,
            location=location_data,
            is_fraud=is_fraud,
            rule_results=[item.model_dump(mode="json", by_alias=True) for item in rule_results],
            metadata_=payload.metadata,
        )

        now = datetime.now(UTC)
        possible = payload.timestamp
        if user.id == target_user.id and now > possible:
            possible = now
        if target_user.last_seen_at is None or possible > target_user.last_seen_at:
            target_user.last_seen_at = possible

        await self.transaction_repo.add(transaction)
        await self.uow.commit()
        await self.uow.session.refresh(transaction)

        return TransactionDecision(
            transaction=TransactionModel.model_validate(transaction),
            ruleResults=[FraudRuleEvaluationResult.model_validate(item) for item in rule_results],
        )

    async def list_transactions(
        self,
        *,
        user: User,
        user_id: UUID | None,
        status: TransactionStatus | None,
        is_fraud: bool | None,
        from_: datetime | None,
        to: datetime | None,
        page: int,
        size: int,
    ) -> tuple[list[Transaction], int]:
        from_, to = normalize_dates(from_, to, gap=90)
        
        if user.role == UserRole.USER:
            user_id = user.id


        transactions, total = await self.transaction_repo.list_transactions(
            user_id=user_id,
            status=status,
            is_fraud=is_fraud,
            from_=from_,
            to=to,
            page=page,
            size=size,
        )

        return transactions, total

    async def get_transaction(
        self,
        id: UUID,
        user: User,
    ) -> TransactionDecision | None:
        transaction = await self.transaction_repo.get_by_id(id)
        if transaction is None:
            return None
        
        if user.role == UserRole.USER and transaction.user_id != user.id:
            raise AppError("You can only view your own transactions", status_code=403)
        
        return TransactionDecision(
            transaction=TransactionModel.model_validate(transaction),
            ruleResults=[FraudRuleEvaluationResult.model_validate(item) for item in transaction.rule_results],
        )

    async def batch_create_transactions(
        self,
        payload: TransactionBatchCreateRequest,
        user: User,
        url_path: str,
    ) -> tuple[bool, TransactionBatchResult]:
        items: list[TransactionBatchResultItem] = []
        are_there_errors = False

        for index, item in enumerate(payload.items):
            item_data = dict(item)
            if user.role == UserRole.USER:
                item_data["userId"] = user.id
            try:
                item_payload = TransactionCreateRequest.model_validate(item_data)
                decision = await self.create_transaction(item_payload, user)
                
                items.append(
                    TransactionBatchResultItem(
                        index=index,
                        decision=decision,
                        error=None,
                    )
                )
            except AppError as exc:
                are_there_errors = True
                code = exc.code or obtain_code(exc.status_code)
                error = ApiError(
                    code=code,
                    message=exc.message,
                    traceId=str(uuid4()),
                    timestamp=datetime.now(UTC),
                    path=url_path,
                    details=exc.details,
                )
                
                items.append(TransactionBatchResultItem(index=index, error=error, decision=None))
                
            except PydanticValidationError as exc:
                are_there_errors = True
                field_errors: list[FieldError] = []
                for error in exc.errors():
                    loc = error.get("loc", ())
                    field_parts = [str(item) for item in loc if item not in {"body", "query", "path"}]
                    field = ".".join(field_parts) if field_parts else "body"
                    field_errors.append(
                        FieldError(
                            field=field,
                            issue=error.get("msg", "something strange happened"),
                            rejectedValue=predicament(error.get("input")),
                        )
                    )
                error = ApiError(
                    code=ErrorCode.VALIDATION_FAILED,
                    message="Validation of some fields failed",
                    traceId=str(uuid4()),
                    timestamp=datetime.now(UTC),
                    path=url_path,
                    details={
                        "fieldErrors": [item.model_dump(mode="json", by_alias=True) for item in field_errors]
                    },
                )
                items.append(TransactionBatchResultItem(index=index, error=error, decision=None))
                
            except Exception:
                are_there_errors = True
                # To enable rollback, we need a commit to happen in create_transaction
                # Rollback is needed to resurrect the transaction in case of error
                await self.uow.session.rollback()
                error = ApiError(
                    code=ErrorCode.INTERNAL_SERVER_ERROR,
                    message="Internal server error",
                    traceId=str(uuid4()),
                    timestamp=datetime.now(UTC),
                    path=url_path,
                )
                items.append(TransactionBatchResultItem(index=index, error=error, decision=None))

        result = TransactionBatchResult(items=items)
        
        return are_there_errors, result
