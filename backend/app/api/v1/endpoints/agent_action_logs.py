from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.agent_action_log import (
    AgentActionLogCreate,
    AgentActionLogUpdate,
    AgentActionLogResponse,
)

from app.services.agent_action_log_service import AgentActionLogService


router = APIRouter(
    prefix="/agent-action-logs",
    tags=["Agent Action History"]
)


# --------------------------------------------------
# CREATE AGENT ACTION LOG
# --------------------------------------------------

@router.post(
    "",
    response_model=AgentActionLogResponse,
    status_code=status.HTTP_201_CREATED
)
def create_agent_action_log(
    request: AgentActionLogCreate,
    db: Session = Depends(get_db)
):

    service = AgentActionLogService(db)

    try:
        return service.create_log(
            request.model_dump()
        )

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )


# --------------------------------------------------
# GET ALL AGENT ACTION LOGS
# --------------------------------------------------

@router.get(
    "",
    response_model=list[AgentActionLogResponse]
)
def get_all_agent_action_logs(
    db: Session = Depends(get_db)
):

    service = AgentActionLogService(db)

    return service.get_all_logs()


# --------------------------------------------------
# GET AGENT ACTION LOGS BY SESSION
# --------------------------------------------------

@router.get(
    "/session/{session_id}",
    response_model=list[AgentActionLogResponse]
)
def get_agent_action_logs_by_session(
    session_id: str,
    db: Session = Depends(get_db)
):

    service = AgentActionLogService(db)

    return service.get_logs_by_session(session_id)


# --------------------------------------------------
# GET AGENT ACTION LOG BY ID
# --------------------------------------------------

@router.get(
    "/{log_id}",
    response_model=AgentActionLogResponse
)
def get_agent_action_log_by_id(
    log_id: UUID,
    db: Session = Depends(get_db)
):

    service = AgentActionLogService(db)

    log = service.get_log_by_id(log_id)

    if log is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent action log not found."
        )

    return log


# --------------------------------------------------
# UPDATE AGENT ACTION LOG
# --------------------------------------------------

@router.patch(
    "/{log_id}",
    response_model=AgentActionLogResponse
)
def update_agent_action_log(
    log_id: UUID,
    request: AgentActionLogUpdate,
    db: Session = Depends(get_db)
):

    service = AgentActionLogService(db)

    log = service.get_log_by_id(log_id)

    if log is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent action log not found."
        )

    try:
        update_data = request.model_dump(
            exclude_unset=True
        )

        return service.update_log(
            log=log,
            update_data=update_data
        )

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )


# --------------------------------------------------
# UPDATE CONFIRMATION STATUS
# --------------------------------------------------

@router.patch(
    "/{log_id}/confirmation",
    response_model=AgentActionLogResponse
)
def update_confirmation_status(
    log_id: UUID,
    confirmation_status: str,
    db: Session = Depends(get_db)
):

    service = AgentActionLogService(db)

    log = service.get_log_by_id(log_id)

    if log is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent action log not found."
        )

    try:
        return service.update_confirmation_status(
            log=log,
            confirmation_status=confirmation_status
        )

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )


# --------------------------------------------------
# UPDATE EXECUTION STATUS
# --------------------------------------------------

@router.patch(
    "/{log_id}/execution",
    response_model=AgentActionLogResponse
)
def update_execution_status(
    log_id: UUID,
    execution_status: str,
    execution_result: dict | None = None,
    error_message: str | None = None,
    db: Session = Depends(get_db)
):

    service = AgentActionLogService(db)

    log = service.get_log_by_id(log_id)

    if log is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent action log not found."
        )

    try:
        return service.update_execution_status(
            log=log,
            execution_status=execution_status,
            execution_result=execution_result,
            error_message=error_message
        )

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )