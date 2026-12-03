from decimal import Decimal
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class InventoryTransactionResponse(BaseModel):
    transaction_id: UUID

    product_id: UUID
    product_name: str

    transaction_type: str
    quantity: Decimal

    previous_stock: Decimal
    new_stock: Decimal

    reason: str | None
    reference_id: UUID | None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)