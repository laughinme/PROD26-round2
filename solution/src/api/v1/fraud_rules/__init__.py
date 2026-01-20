from fastapi import APIRouter


def get_fraud_rules_router() -> APIRouter:
    from .rules import router as rules_router
    from .id import get_fraud_rule_id_router
    from .validation import router as validation_router

    no_prefix_router = APIRouter(
        tags=['FraudRules'],
        responses={401: {"description": "Not authorized"}}
    )
    no_prefix_router.include_router(rules_router)

    router = APIRouter(prefix='/fraud-rules')

    router.include_router(get_fraud_rule_id_router())
    router.include_router(validation_router)
    
    no_prefix_router.include_router(router)
    
    return no_prefix_router
