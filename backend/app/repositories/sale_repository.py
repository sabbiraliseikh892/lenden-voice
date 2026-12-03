from sqlalchemy import func
from sqlalchemy.orm import Session


from app.models import Sale, SaleItem, Product, InventoryTransaction


class SaleRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_product_for_update(self, product_id):
        return (
            self.db.query(Product)
            .filter(Product.id == product_id)
            .with_for_update()
            .first()
        )

    def create_sale(self, sale):
        self.db.add(sale)
        self.db.flush()

        return sale

    def create_sale_item(self, sale_item):
        self.db.add(sale_item)

    def create_inventory_transaction(self, transaction):
        self.db.add(transaction)

    def get_sale_by_id(self, sale_id):
        return (
            self.db.query(Sale)
            .filter(Sale.id == sale_id)
            .first()
        )

    def get_all_sales(self):
        return (
            self.db.query(Sale)
            .order_by(Sale.created_at.desc())
            .all()
        )

    def get_daily_sales_count(self, start_datetime, end_datetime):
        return (
        self.db.query(func.count(Sale.id))
        .filter(
            Sale.created_at >= start_datetime,
            Sale.created_at < end_datetime,
            Sale.status == "COMPLETED"
        )
        .scalar()
        or 0
    )


    def get_daily_sales_revenue(self, start_datetime, end_datetime):
       return (
        self.db.query(func.coalesce(func.sum(Sale.total_amount), 0))
        .filter(
            Sale.created_at >= start_datetime,
            Sale.created_at < end_datetime,
            Sale.status == "COMPLETED"
        )
        .scalar()
    )


    def get_daily_items_sold(self, start_datetime, end_datetime):
        return (
        self.db.query(func.coalesce(func.sum(SaleItem.quantity), 0))
        .join(Sale, SaleItem.sale_id == Sale.id)
        .filter(
            Sale.created_at >= start_datetime,
            Sale.created_at < end_datetime,
            Sale.status == "COMPLETED"
        )
        .scalar()
    )


    def get_daily_product_summary(self, start_datetime, end_datetime):
        return (
        self.db.query(
            Product.name.label("product_name"),
            func.sum(SaleItem.quantity).label("quantity_sold"),
            func.sum(SaleItem.total_amount).label("revenue")
        )
        .join(SaleItem, SaleItem.product_id == Product.id)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .filter(
            Sale.created_at >= start_datetime,
            Sale.created_at < end_datetime,
            Sale.status == "COMPLETED"
        )
        .group_by(Product.id, Product.name)
        .order_by(Product.name)
        .all()
    )