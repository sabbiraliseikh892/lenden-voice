
from sqlalchemy.orm import Session

from app.models.reminder import Reminder


class ReminderRepository:

    def __init__(self, db: Session):
        self.db = db

    def create_reminder(self, reminder: Reminder):
        self.db.add(reminder)

        self.db.flush()

        return reminder

    def get_all_reminders(self):
        return (
            self.db.query(Reminder)
            .order_by(Reminder.reminder_time.asc())
            .all()
        )

    def get_pending_reminders(self):
        return (
            self.db.query(Reminder)
            .filter(Reminder.is_completed == False)
            .order_by(Reminder.reminder_time.asc())
            .all()
        )

    def get_reminder_by_id(self, reminder_id):
        return (
            self.db.query(Reminder)
            .filter(Reminder.id == reminder_id)
            .first()
        )

    def get_due_reminders(self, current_time):
        return (
            self.db.query(Reminder)
            .filter(
                Reminder.is_completed == False,
                Reminder.reminder_time <= current_time
            )
            .order_by(Reminder.reminder_time.asc())
            .all()
        )

    def get_pending_low_stock_reminder(self, product_id):
        return (
            self.db.query(Reminder)
            .filter(
                Reminder.product_id == product_id,
                Reminder.reminder_type == "LOW_STOCK",
                Reminder.is_completed == False
            )
            .first()
        )

    def get_pending_low_stock_reminders(self):
        return (
            self.db.query(Reminder)
            .filter(
                Reminder.reminder_type == "LOW_STOCK",
                Reminder.is_completed == False
            )
            .order_by(Reminder.reminder_time.asc())
            .all()
        )

    def mark_completed(self, reminder):
        reminder.is_completed = True

        self.db.flush()

        return reminder

    def delete_reminder(self, reminder):
        self.db.delete(reminder)

        self.db.flush()
