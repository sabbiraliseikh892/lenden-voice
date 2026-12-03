
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models import InventoryTransaction
from app.repositories.inventory_repository import InventoryRepository
from app.services.reminder_service import ReminderService


class InventoryService:

    def __init__(self, db: Session):
        self.db = db
        self.repository = InventoryRepository(db)

    # =====================================================
    # INVENTORY STATUS
    # =====================================================

    @staticmethod
    def get_stock_status(product):

        current_stock = Decimal(str(product.current_stock))
        minimum_stock = Decimal(str(product.minimum_stock))

        if current_stock == 0:
            return "OUT_OF_STOCK"

        if current_stock <= minimum_stock:
            return "LOW_STOCK"

        return "IN_STOCK"

    # =====================================================
    # INVENTORY RESPONSE FORMAT
    # =====================================================

    @staticmethod
    def format_inventory(product):

        return {
            "product_id": product.id,
            "product_name": product.name,
            "category": product.category,
            "unit": product.unit,
            "current_stock": product.current_stock,
            "minimum_stock": product.minimum_stock,
            "status": InventoryService.get_stock_status(product)
        }

    # =====================================================
    # GET INVENTORY
    # =====================================================

    def get_all_inventory(self):

        products = self.repository.get_all_inventory()

        return [
            self.format_inventory(product)
            for product in products
        ]

    # =====================================================
    # GET LOW STOCK
    # =====================================================

    def get_low_stock_products(self):

        products = self.repository.get_low_stock_products()

        return [
            self.format_inventory(product)
            for product in products
        ]

    # =====================================================
    # GET PRODUCT INVENTORY
    # =====================================================

    def get_product_inventory(self, product_id):

        product = self.repository.get_product_inventory(
            product_id
        )

        if product is None:
            return None

        return self.format_inventory(product)

    # =====================================================
    # INVENTORY ADJUSTMENT
    # =====================================================

    def adjust_inventory(
        self,
        product_id,
        quantity: Decimal,
        transaction_type: str,
        reason: str | None = None
    ):

        quantity = Decimal(quantity)

        # ---------------------------------------------
        # Validate quantity
        # ---------------------------------------------

        if quantity <= 0:
            raise ValueError(
                "Quantity must be greater than zero."
            )

        # ---------------------------------------------
        # Validate transaction type
        # ---------------------------------------------

        allowed_transaction_types = {
            "STOCK_IN",
            "STOCK_OUT",
            "DAMAGE"
        }

        if transaction_type not in allowed_transaction_types:
            raise ValueError(
                "Invalid transaction type."
            )

        try:

            # -----------------------------------------
            # Lock product row
            # -----------------------------------------

            product = self.repository.get_product_for_update(
                product_id
            )

            if product is None:
                raise ValueError(
                    "Product not found."
                )

            # -----------------------------------------
            # Calculate stock
            # -----------------------------------------

            previous_stock = Decimal(
                product.current_stock
            )

            if transaction_type == "STOCK_IN":

                new_stock = previous_stock + quantity

            elif transaction_type in {
                "STOCK_OUT",
                "DAMAGE"
            }:

                if previous_stock < quantity:
                    raise ValueError(
                        f"Insufficient stock. Available stock: "
                        f"{previous_stock} {product.unit}."
                    )

                new_stock = previous_stock - quantity

            # -----------------------------------------
            # Update product stock
            # -----------------------------------------

            product.current_stock = new_stock

            # -----------------------------------------
            # Synchronize low stock reminder
            # -----------------------------------------

            reminder_service = ReminderService(self.db)

            reminder_service.sync_low_stock_reminder(
                product
            )

            # -----------------------------------------
            # Create inventory transaction
            # -----------------------------------------

            inventory_transaction = InventoryTransaction(
                product_id=product.id,
                transaction_type=transaction_type,
                quantity=quantity,
                previous_stock=previous_stock,
                new_stock=new_stock,
                reason=reason,
                reference_id=None
            )

            self.repository.create_inventory_transaction(
                inventory_transaction
            )

            # -----------------------------------------
            # Commit transaction
            # -----------------------------------------

            self.db.commit()

            # -----------------------------------------
            # Refresh persisted data
            # -----------------------------------------

            self.db.refresh(product)

            self.db.refresh(
                inventory_transaction
            )

            # -----------------------------------------
            # Verify stock
            # -----------------------------------------

            persisted_stock = Decimal(
                product.current_stock
            )

            if persisted_stock != new_stock:

                raise RuntimeError(
                    "Inventory adjustment verification failed."
                )

            # -----------------------------------------
            # Return response
            # -----------------------------------------

            return {
                "transaction_id": inventory_transaction.id,
                "product_id": product.id,
                "product_name": product.name,
                "transaction_type": transaction_type,
                "quantity": quantity,
                "previous_stock": previous_stock,
                "new_stock": persisted_stock,
                "reason": reason,
                "status": "COMPLETED",
                "created_at": inventory_transaction.created_at
            }

        except Exception:

            self.db.rollback()

            raise
