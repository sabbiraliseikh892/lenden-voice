
from sqlalchemy.orm import Session

from app.repositories.conversation_repository import (
    ConversationRepository
)


class ConversationService:

    def __init__(self, db: Session):
        self.db = db
        self.repository = ConversationRepository(db)

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str
    ):
        try:
            conversation = (
                self.repository.get_or_create_conversation(
                    session_id
                )
            )

            message = self.repository.create_message(
                conversation_id=conversation.id,
                role=role,
                content=content
            )

            self.db.commit()
            self.db.refresh(message)

            return message

        except Exception:
            self.db.rollback()
            raise

    def get_conversation_history(
        self,
        session_id: str,
        limit: int = 20
    ):
        conversation = self.repository.get_by_session_id(
            session_id
        )

        if conversation is None:
            return []

        return self.repository.get_messages(
            conversation_id=conversation.id,
            limit=limit
        )
