from fastapi import APIRouter

from app.api.v1.endpoints import (
    products,
    inventory,
    sales,
    reminders,
    agent_action_logs,
     conversation
)

api_router = APIRouter()

api_router.include_router(products.router)
api_router.include_router(inventory.router)
api_router.include_router(sales.router)
api_router.include_router(reminders.router)
api_router.include_router(agent_action_logs.router)
api_router.include_router(conversation.router)