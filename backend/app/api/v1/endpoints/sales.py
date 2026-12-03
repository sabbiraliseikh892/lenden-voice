from uuid import UUID
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.sale import (
    SaleCreateRequest,
    SaleCreatedResponse,
    DailySalesSummaryResponse
)
from app.services.sale_service import SaleService


router = APIRouter(
    prefix="/sales",
    tags=["Sales"]
)


@router.post(
    "",
    response_model=SaleCreatedResponse,
    status_code=201
)
def create_sale(
    request: SaleCreateRequest,
    db: Session = Depends(get_db)
):
    service = SaleService(db)

    try:
        result = service.record_sale(
            product_id=request.product_id,
            quantity=request.quantity
        )

        return result

    except ValueError as error:
        message = str(error)

        if message == "Product not found.":
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=400,
            detail=message
        )


@router.get("")
def get_sales(
    db: Session = Depends(get_db)
):
    service = SaleService(db)

    return service.repository.get_all_sales()

@router.get(
    "/daily-summary",
    response_model=DailySalesSummaryResponse
)
def get_daily_sales_summary(
    target_date: date = None,
    db: Session = Depends(get_db)
):
    service = SaleService(db)

    return service.get_daily_sales_summary(
        target_date=target_date
    )