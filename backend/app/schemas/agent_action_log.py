from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AgentActionLogCreate(BaseModel):
    session_id: str | None = None
    user_input: str

    detected_intent: str | None = None
    action_name: str | None = None
    action_parameters: dict[str, Any] | None = None

    confirmation_required: bool = False
    confirmation_status: str = "NOT_REQUIRED"
    execution_status: str = "PENDING"

    execution_result: dict[str, Any] | None = None
    error_message: str | None = None


class AgentActionLogUpdate(BaseModel):
    detected_intent: str | None = None
    action_name: str | None = None
    action_parameters: dict[str, Any] | None = None

    confirmation_required: bool | None = None
    confirmation_status: str | None = None
    execution_status: str | None = None

    execution_result: dict[str, Any] | None = None
    error_message: str | None = None


class AgentActionLogResponse(BaseModel):
    id: UUID
    session_id: str | None

    user_input: str
    detected_intent: str | None
    action_name: str | None
    action_parameters: dict[str, Any] | None

    confirmation_required: bool
    confirmation_status: str
    execution_status: str

    execution_result: dict[str, Any] | None
    error_message: str | None

    created_at: datetime
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)