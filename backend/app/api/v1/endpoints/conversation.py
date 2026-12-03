
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.conversation import (
    ConversationRequest,
    ConversationResponse
)

from app.agent.tools.gemini_agent import GeminiAgent


router = APIRouter(
    prefix="/conversation",
    tags=["Conversation"]
)


@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_200_OK
)
def create_conversation(
    request: ConversationRequest,
    db: Session = Depends(get_db)
):

    # ---------------------------------------------
    # CREATE OR REUSE SESSION ID
    # ---------------------------------------------

    session_id = request.session_id or str(uuid4())

    # ---------------------------------------------
    # INITIALIZE GEMINI AGENT
    # ---------------------------------------------

    agent = GeminiAgent(db)

    # ---------------------------------------------
    # GENERATE AI RESPONSE
    # ---------------------------------------------

    try:

        assistant_response = agent.generate_response(
            user_message=request.message,
            session_id=session_id
        )

        return ConversationResponse(
            session_id=session_id,
            user_message=request.message,
            assistant_response=assistant_response
        )

    except Exception as error:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unable to generate response: {str(error)}"
        )
