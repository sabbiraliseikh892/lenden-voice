import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    String,
    Text,
    Boolean,
    DateTime,
    JSON
)

from sqlalchemy.dialects.postgresql import UUID

from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AgentActionLog(Base):

    __tablename__ = "agent_action_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    user_input: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    detected_intent: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    action_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    action_parameters: Mapped[dict[str, Any] | None] = mapped_column(
        JSON,
        nullable=True
    )

    confirmation_required: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    confirmation_status: Mapped[str] = mapped_column(
        String(30),
        default="NOT_REQUIRED",
        nullable=False
    )

    execution_status: Mapped[str] = mapped_column(
        String(30),
        default="PENDING",
        nullable=False
    )

    execution_result: Mapped[dict[str, Any] | None] = mapped_column(
        JSON,
        nullable=True
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )