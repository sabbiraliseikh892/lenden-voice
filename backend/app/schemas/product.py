from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProductResponse(BaseModel):
    id: UUID
    name: str
    category: str | None
    unit: str

    current_stock: Decimal
    minimum_stock: Decimal

    purchase_price: Decimal
    selling_price: Decimal

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)