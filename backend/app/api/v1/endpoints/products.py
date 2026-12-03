from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.product import ProductResponse
from app.services.product_service import ProductService


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.get(
    "",
    response_model=list[ProductResponse]
)
def get_products(
    db: Session = Depends(get_db)
):
    service = ProductService(db)

    return service.get_all_products()


@router.get(
    "/search",
    response_model=list[ProductResponse]
)
def search_products(
    query: str = Query(
        ...,
        min_length=1,
        description="Product name to search"
    ),
    db: Session = Depends(get_db)
):
    service = ProductService(db)

    products = service.search_products(query)

    return products


@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: UUID,
    db: Session = Depends(get_db)
):
    service = ProductService(db)

    product = service.get_product_by_id(product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product