from fastapi import APIRouter


def get_fraud_rules_router() -> APIRouter:
    from .rules import router as rules_router

    router = APIRouter(
        prefix='/fraud-rules',
        tags=['FraudRules'],
        responses={401: {"description": "Not authorized"}}
    )

    router.include_router(rules_router)
    
    return router
