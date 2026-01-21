from database.relational_db import (
    FraudRulesInterface,
    Transaction,
    TransactionInterface,
    UoW,
    UserInterface,
    User,
)
from domain.errors import AppError
from domain.transactions import (
    FraudRuleEvaluationResult,
    TransactionCreateRequest,
    TransactionDecision,
    TransactionStatus,
    TransactionModel
)
from domain.users import UserRole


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
        actor: User,
    ) -> TransactionDecision:
        target_user = actor
        if actor.id != payload.user_id:
            if actor.role != UserRole.ADMIN:
                raise AppError("You can only create transactions for yourself", status_code=403)
        
            target_user = await self.user_repo.get_by_id(payload.user_id)
            if target_user is None:
                raise AppError("User not found", status_code=404)
        
        if not target_user.is_active:
            raise AppError("User is inactive", status_code=403)
        
        rules = await self.fr_repo.list_active()

        rule_results: list[FraudRuleEvaluationResult] = []
        matched_any = False

        for rule in rules:
            matched = False
            description = "Rule evaluation is not yet supported"
            if matched:
                matched_any = True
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
            location_data = payload.location.model_dump(exclude_none=True)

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
            rule_results=[item.model_dump(by_alias=True) for item in rule_results],
            metadata_=payload.metadata,
        )

        await self.transaction_repo.add(transaction)
        # await self.uow.flush()

        return TransactionDecision(
            transaction=TransactionModel.model_validate(transaction),
            ruleResults=rule_results,
        )
