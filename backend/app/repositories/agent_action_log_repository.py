import uuid
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models.agent_action_log import AgentActionLog


class AgentActionLogRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, log_data: dict[str, Any]) -> AgentActionLog:
        log = AgentActionLog(**log_data)

        self.db.add(log)
        self.db.flush()

        return log

    def get_by_id(self, log_id: uuid.UUID) -> AgentActionLog | None:
        return (
            self.db.query(AgentActionLog)
            .filter(AgentActionLog.id == log_id)
            .first()
        )

    def get_all(self) -> list[AgentActionLog]:
        return (
            self.db.query(AgentActionLog)
            .order_by(AgentActionLog.created_at.desc())
            .all()
        )

    def get_by_session_id(
        self,
        session_id: str,
    ) -> list[AgentActionLog]:
        return (
            self.db.query(AgentActionLog)
            .filter(AgentActionLog.session_id == session_id)
            .order_by(AgentActionLog.created_at.desc())
            .all()
        )

    def update(self, log: AgentActionLog, update_data: dict[str, Any]) -> AgentActionLog:
        for key, value in update_data.items():
            setattr(log, key, value)

        self.db.flush()

        return log

    def update_execution_status(
        self,
        log: AgentActionLog,
        execution_status: str,
        execution_result: dict[str, Any] | None = None,
        error_message: str | None = None,
    ) -> AgentActionLog:

        log.execution_status = execution_status
        log.execution_result = execution_result
        log.error_message = error_message

        if execution_status in ("SUCCESS", "FAILED"):
            log.completed_at = datetime.now()

        self.db.flush()

        return log

    def update_confirmation_status(
        self,
        log: AgentActionLog,
        confirmation_status: str,
    ) -> AgentActionLog:

        log.confirmation_status = confirmation_status
        self.db.flush()

        return log