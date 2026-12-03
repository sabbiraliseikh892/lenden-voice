
from pydantic import BaseModel, Field


class ConversationRequest(BaseModel):
    message: str = Field(
        min_length=1,
        description="Message sent by the user."
    )

    session_id: str | None = Field(
        default=None,
        description="Conversation session identifier."
    )


class ConversationResponse(BaseModel):
    session_id: str
    user_message: str
    assistant_response: str
