
from app.core.database import Base, engine

# Import models so SQLAlchemy knows about them
from app.models import (
    Product,
    Sale,
    SaleItem,
    InventoryTransaction,
    Reminder,
    AgentActionLog,
    Conversation,
    ConversationMessage
)


def create_tables():
    Base.metadata.create_all(bind=engine)
