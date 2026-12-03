from typing import Any
import uuid

from sqlalchemy.orm import Session

from app.repositories.agent_action_log_repository import AgentActionLogRepository
from app.models.agent_action_log import AgentActionLog


class AgentActionLogService:

    def __init__(self, db: Session):
        self.db = db
        self.repository = AgentActionLogRepository(db)

    def create_log(self, log_data: dict[str, Any]) -> AgentActionLog:
        try:
            log = self.repository.create(log_data)
            self.db.commit()
            self.db.refresh(log)

            return log

        except Exception:
            self.db.rollback()
            raise

    def get_log_by_id(self, log_id: uuid.UUID) -> AgentActionLog | None:
        return self.repository.get_by_id(log_id)

    def get_all_logs(self) -> list[AgentActionLog]:
        return self.repository.get_all()

    def get_logs_by_session(
        self,
        session_id: str,
    ) -> list[AgentActionLog]:
        return self.repository.get_by_session_id(session_id)

    def update_log(
        self,
        log: AgentActionLog,
        update_data: dict[str, Any],
    ) -> AgentActionLog:
        try:
            updated_log = self.repository.update(log, update_data)

            self.db.commit()
            self.db.refresh(updated_log)

            return updated_log

        except Exception:
            self.db.rollback()
            raise

    def update_execution_status(
        self,
        log: AgentActionLog,
        execution_status: str,
        execution_result: dict[str, Any] | None = None,
        error_message: str | None = None,
    ) -> AgentActionLog:
        try:
            updated_log = self.repository.update_execution_status(
                log=log,
                execution_status=execution_status,
                execution_result=execution_result,
                error_message=error_message,
            )

            self.db.commit()
            self.db.refresh(updated_log)

            return updated_log

        except Exception:
            self.db.rollback()
            raise

    def update_confirmation_status(
        self,
        log: AgentActionLog,
        confirmation_status: str,
    ) -> AgentActionLog:
        try:
            updated_log = self.repository.update_confirmation_status(
                log=log,
                confirmation_status=confirmation_status,
            )

            self.db.commit()
            self.db.refresh(updated_log)

            return updated_log

        except Exception:
            self.db.rollback()
            raise