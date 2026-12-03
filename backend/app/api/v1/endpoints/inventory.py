from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import InventoryResponse
from app.services.inventory_service import InventoryService

from app.schemas.inventory_transaction import (
    InventoryTransactionResponse
)
from app.schemas.inventory import (
    InventoryResponse,
    InventoryAdjustmentRequest,
    InventoryAdjustmentResponse
)

from app.services.inventory_transaction_service import (
    InventoryTransactionService
)


router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)


@router.get(
    "",
    response_model=list[InventoryResponse]
)
def get_inventory(
    db: Session = Depends(get_db)
):
    service = InventoryService(db)

    return service.get_all_inventory()


@router.get(
    "/low-stock",
    response_model=list[InventoryResponse]
)
def get_low_stock_inventory(
    db: Session = Depends(get_db)
):
    service = InventoryService(db)

    return service.get_low_stock_products()




@router.get(
    "/transactions",
    response_model=list[InventoryTransactionResponse]
)
def get_inventory_transactions(
    db: Session = Depends(get_db)
):
    service = InventoryTransactionService(db)

    return service.get_all_transactions()


@router.get(
    "/transactions/recent",
    response_model=list[InventoryTransactionResponse]
)
def get_recent_inventory_transactions(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100."
        )

    service = InventoryTransactionService(db)

    return service.get_recent_transactions(limit)


@router.get(
    "/transactions/{product_id}",
    response_model=list[InventoryTransactionResponse]
)
def get_product_inventory_transactions(
    product_id: UUID,
    db: Session = Depends(get_db)
):
    service = InventoryTransactionService(db)

    return service.get_transactions_by_product(product_id)


@router.post(
    "/adjustments",
    response_model=InventoryAdjustmentResponse,
    status_code=200
)
def adjust_inventory(
    request: InventoryAdjustmentRequest,
    db: Session = Depends(get_db)
):
    service = InventoryService(db)

    try:
        result = service.adjust_inventory(
            product_id=request.product_id,
            quantity=request.quantity,
            transaction_type=request.transaction_type,
            reason=request.reason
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

    

@router.get(
    "/{product_id}",
    response_model=InventoryResponse
)
def get_product_inventory(
    product_id: UUID,
    db: Session = Depends(get_db)
):
    service = InventoryService(db)

    inventory = service.get_product_inventory(product_id)

    if inventory is None:
        raise HTTPException(
            status_code=404,
            detail="Product inventory not found"
        )

    return inventory