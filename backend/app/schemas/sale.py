from datetime import datetime
from decimal import Decimal
from uuid import UUID
from typing import List
from datetime import date


from pydantic import BaseModel, Field, ConfigDict


class SaleCreateRequest(BaseModel):
    product_id: UUID

    quantity: Decimal = Field(
        gt=0,
        description="Quantity to sell"
    )


class SaleResponse(BaseModel):
    id: UUID
    total_amount: Decimal
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SaleItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    quantity: Decimal
    unit_price: Decimal
    total_amount: Decimal

    model_config = ConfigDict(from_attributes=True)


class SaleDetailResponse(BaseModel):
    id: UUID
    total_amount: Decimal
    status: str
    created_at: datetime
    items: list[SaleItemResponse]

    model_config = ConfigDict(from_attributes=True)


class SaleCreatedResponse(BaseModel):
    sale_id: UUID
    product_id: UUID
    product_name: str
    quantity_sold: Decimal
    unit_price: Decimal
    total_amount: Decimal
    previous_stock: Decimal
    new_stock: Decimal
    status: str
    created_at: datetime

class DailySalesProductSummary(BaseModel):
    product_name: str
    quantity_sold: Decimal
    revenue: Decimal

class DailySalesSummaryResponse(BaseModel):
    date: date
    total_sales: int
    total_revenue: Decimal
    total_items_sold: Decimal
    products: List[DailySalesProductSummary]

