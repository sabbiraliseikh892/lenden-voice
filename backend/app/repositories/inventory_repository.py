from sqlalchemy.orm import Session

from app.models import Product, InventoryTransaction


class InventoryRepository:

    def __init__(self, db: Session):
        self.db = db

    # =====================================================
    # INVENTORY QUERIES
    # =====================================================

    def get_all_inventory(self):
        return (
            self.db.query(Product)
            .order_by(Product.name)
            .all()
        )

    def get_low_stock_products(self):
        return (
            self.db.query(Product)
            .filter(
                Product.current_stock <= Product.minimum_stock
            )
            .order_by(Product.name)
            .all()
        )

    def get_product_inventory(self, product_id):
        return (
            self.db.query(Product)
            .filter(Product.id == product_id)
            .first()
        )

    # =====================================================
    # INVENTORY ADJUSTMENT
    # =====================================================

    def get_product_for_update(self, product_id):
        """
        Retrieve product and lock its database row.

        Prevents concurrent inventory operations from
        modifying the same product stock simultaneously.
        """

        return (
            self.db.query(Product)
            .filter(Product.id == product_id)
            .with_for_update()
            .first()
        )

    def create_inventory_transaction(self, transaction):
        """
        Add inventory transaction to the current session.

        Commit will be handled by InventoryService.
        """

        self.db.add(transaction)

        return transaction