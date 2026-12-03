from decimal import Decimal
from uuid import UUID
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict,Field

class InventoryResponse(BaseModel):
    product_id: UUID
    product_name: str
    category: str | None
    unit: str

    current_stock: Decimal
    minimum_stock: Decimal

    status: str

    model_config = ConfigDict(from_attributes=True)


class InventoryResponse(BaseModel):
    product_id: UUID
    product_name: str
    category: str | None
    unit: str

    current_stock: Decimal
    minimum_stock: Decimal

    status: str

    model_config = ConfigDict(from_attributes=True)


# =====================================================
# INVENTORY ADJUSTMENT REQUEST
# =====================================================

class InventoryAdjustmentRequest(BaseModel):

    product_id: UUID

    quantity: Decimal = Field(
        gt=0,
        description="Adjustment quantity must be greater than zero"
    )

    transaction_type: Literal[
        "STOCK_IN",
        "STOCK_OUT",
        "DAMAGE"
    ]

    reason: str | None = Field(
        default=None,
        max_length=255
    )


# =====================================================
# INVENTORY ADJUSTMENT RESPONSE
# =====================================================

class InventoryAdjustmentResponse(BaseModel):

    transaction_id: UUID

    product_id: UUID
    product_name: str

    transaction_type: str

    quantity: Decimal

    previous_stock: Decimal
    new_stock: Decimal

    reason: str | None

    status: str

    created_at: datetime