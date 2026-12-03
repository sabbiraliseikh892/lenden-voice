
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from app.models.reminder import Reminder
from app.repositories.reminder_repository import ReminderRepository


class ReminderService:

    def __init__(self, db):
        self.db = db
        self.repository = ReminderRepository(db)

    # --------------------------------------------------
    # AUTOMATIC LOW STOCK REMINDER
    # --------------------------------------------------

    def sync_low_stock_reminder(self, product):

        current_stock = Decimal(str(product.current_stock))
        minimum_stock = Decimal(str(product.minimum_stock))

        reminder = self.repository.get_pending_low_stock_reminder(
            product.id
        )

        # CREATE LOW STOCK REMINDER
        if current_stock <= minimum_stock:

            if reminder is None:

                reminder = Reminder(
                    title=f"Low stock alert: {product.name}",
                    description=(
                        f"{product.name} has only "
                        f"{current_stock} {product.unit} remaining. "
                        f"Minimum stock level is "
                        f"{minimum_stock} {product.unit}."
                    ),
                    reminder_time=datetime.now(timezone.utc),
                    is_completed=False,
                    reminder_type="LOW_STOCK",
                    product_id=product.id
                )

                self.repository.create_reminder(reminder)

        # COMPLETE REMINDER WHEN STOCK IS REPLENISHED
        else:

            if reminder is not None:

                self.repository.mark_completed(reminder)

    # --------------------------------------------------
    # CREATE REMINDER
    # --------------------------------------------------

    def create_reminder(
        self,
        title: str,
        description: str | None,
        reminder_time: datetime
    ):

        if not title or not title.strip():
            raise ValueError("Reminder title is required.")

        reminder = Reminder(
            title=title.strip(),
            description=description,
            reminder_time=reminder_time,
            is_completed=False
        )

        try:
            self.repository.create_reminder(reminder)

            self.db.commit()

            self.db.refresh(reminder)

            return reminder

        except Exception:
            self.db.rollback()
            raise

    # --------------------------------------------------
    # GET ALL REMINDERS
    # --------------------------------------------------

    def get_all_reminders(self):

        return self.repository.get_all_reminders()

    # --------------------------------------------------
    # GET PENDING REMINDERS
    # --------------------------------------------------

    def get_pending_reminders(self):

        return self.repository.get_pending_reminders()

    # --------------------------------------------------
    # GET REMINDER BY ID
    # --------------------------------------------------

    def get_reminder_by_id(self, reminder_id: UUID):

        reminder = self.repository.get_reminder_by_id(
            reminder_id
        )

        if reminder is None:
            raise ValueError("Reminder not found.")

        return reminder

    # --------------------------------------------------
    # GET DUE REMINDERS
    # --------------------------------------------------

    def get_due_reminders(self):

        current_time = datetime.now(timezone.utc)

        return self.repository.get_due_reminders(
            current_time
        )

    # --------------------------------------------------
    # MARK REMINDER COMPLETED
    # --------------------------------------------------

    def complete_reminder(self, reminder_id: UUID):

        reminder = self.repository.get_reminder_by_id(
            reminder_id
        )

        if reminder is None:
            raise ValueError("Reminder not found.")

        if reminder.is_completed:
            raise ValueError("Reminder is already completed.")

        try:
            self.repository.mark_completed(reminder)

            self.db.commit()

            self.db.refresh(reminder)

            return reminder

        except Exception:
            self.db.rollback()
            raise

    # --------------------------------------------------
    # DELETE REMINDER
    # --------------------------------------------------

    def delete_reminder(self, reminder_id: UUID):

        reminder = self.repository.get_reminder_by_id(
            reminder_id
        )

        if reminder is None:
            raise ValueError("Reminder not found.")

        try:
            self.repository.delete_reminder(reminder)

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise
