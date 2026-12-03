from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.reminder import (
    ReminderCreateRequest,
    ReminderResponse
)

from app.services.reminder_service import ReminderService


router = APIRouter(
    prefix="/reminders",
    tags=["Reminders"]
)


# --------------------------------------------------
# CREATE REMINDER
# --------------------------------------------------

@router.post(
    "",
    response_model=ReminderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_reminder(
    request: ReminderCreateRequest,
    db: Session = Depends(get_db)
):

    service = ReminderService(db)

    try:
        reminder = service.create_reminder(
            title=request.title,
            description=request.description,
            reminder_time=request.reminder_time
        )

        return reminder

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


# --------------------------------------------------
# GET ALL REMINDERS
# --------------------------------------------------

@router.get(
    "",
    response_model=list[ReminderResponse]
)
def get_all_reminders(
    db: Session = Depends(get_db)
):

    service = ReminderService(db)

    return service.get_all_reminders()


# --------------------------------------------------
# GET PENDING REMINDERS
# --------------------------------------------------

@router.get(
    "/pending",
    response_model=list[ReminderResponse]
)
def get_pending_reminders(
    db: Session = Depends(get_db)
):

    service = ReminderService(db)

    return service.get_pending_reminders()


# --------------------------------------------------
# GET DUE REMINDERS
# --------------------------------------------------

@router.get(
    "/due",
    response_model=list[ReminderResponse]
)
def get_due_reminders(
    db: Session = Depends(get_db)
):

    service = ReminderService(db)

    return service.get_due_reminders()


# --------------------------------------------------
# GET REMINDER BY ID
# --------------------------------------------------

@router.get(
    "/{reminder_id}",
    response_model=ReminderResponse
)
def get_reminder_by_id(
    reminder_id: UUID,
    db: Session = Depends(get_db)
):

    service = ReminderService(db)

    try:
        return service.get_reminder_by_id(reminder_id)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


# --------------------------------------------------
# MARK REMINDER COMPLETED
# --------------------------------------------------

@router.patch(
    "/{reminder_id}/complete",
    response_model=ReminderResponse
)
def complete_reminder(
    reminder_id: UUID,
    db: Session = Depends(get_db)
):

    service = ReminderService(db)

    try:
        return service.complete_reminder(reminder_id)

    except ValueError as error:

        message = str(error)

        if message == "Reminder not found.":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )


# --------------------------------------------------
# DELETE REMINDER
# --------------------------------------------------

@router.delete(
    "/{reminder_id}"
)
def delete_reminder(
    reminder_id: UUID,
    db: Session = Depends(get_db)
):

    service = ReminderService(db)

    try:
        service.delete_reminder(reminder_id)

        return {
            "message": "Reminder deleted successfully."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )