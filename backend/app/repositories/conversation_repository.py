
from sqlalchemy.orm import Session

from app.models.conversation import (
    Conversation,
    ConversationMessage
)


class ConversationRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_session_id(self, session_id: str):
        return (
            self.db.query(Conversation)
            .filter(Conversation.session_id == session_id)
            .first()
        )

    def create_conversation(self, session_id: str):
        conversation = Conversation(
            session_id=session_id
        )

        self.db.add(conversation)
        self.db.flush()

        return conversation

    def get_or_create_conversation(self, session_id: str):
        conversation = self.get_by_session_id(session_id)

        if conversation is None:
            conversation = self.create_conversation(session_id)

        return conversation

    def create_message(
        self,
        conversation_id,
        role: str,
        content: str
    ):
        message = ConversationMessage(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        self.db.add(message)
        self.db.flush()

        return message

    def get_messages(
        self,
        conversation_id,
        limit: int = 20
    ):
        return (
            self.db.query(ConversationMessage)
            .filter(
                ConversationMessage.conversation_id == conversation_id
            )
            .order_by(ConversationMessage.created_at.desc())
            .limit(limit)
            .all()[::-1]
        )
