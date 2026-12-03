from sqlalchemy.orm import Session

from app.models import InventoryTransaction, Product


class InventoryTransactionRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all_transactions(self):
        return (
            self.db.query(
                InventoryTransaction,
                Product.name.label("product_name")
            )
            .join(
                Product,
                Product.id == InventoryTransaction.product_id
            )
            .order_by(
                InventoryTransaction.created_at.desc()
            )
            .all()
        )

    def get_transactions_by_product(self, product_id):
        return (
            self.db.query(
                InventoryTransaction,
                Product.name.label("product_name")
            )
            .join(
                Product,
                Product.id == InventoryTransaction.product_id
            )
            .filter(
                InventoryTransaction.product_id == product_id
            )
            .order_by(
                InventoryTransaction.created_at.desc()
            )
            .all()
        )

    def get_recent_transactions(self, limit: int = 10):
        return (
            self.db.query(
                InventoryTransaction,
                Product.name.label("product_name")
            )
            .join(
                Product,
                Product.id == InventoryTransaction.product_id
            )
            .order_by(
                InventoryTransaction.created_at.desc()
            )
            .limit(limit)
            .all()
        )