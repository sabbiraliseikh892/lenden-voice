from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class ReminderCreateRequest(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=255
    )

    description: str | None = None

    reminder_time: datetime


class ReminderResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID

    title: str

    description: str | None

    reminder_time: datetime

    is_completed: bool

    created_at: datetime