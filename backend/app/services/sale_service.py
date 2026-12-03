
from decimal import Decimal
from datetime import date, datetime, time, timedelta
from sqlalchemy.orm import Session

from app.models import Sale, SaleItem, InventoryTransaction
from app.repositories.sale_repository import SaleRepository
from app.services.reminder_service import ReminderService


class SaleService:

    def __init__(self, db: Session):
        self.db = db
        self.repository = SaleRepository(db)

    def record_sale(self, product_id, quantity: Decimal):

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        try:
            # Lock the product row while processing this sale
            product = self.repository.get_product_for_update(
                product_id
            )

            if product is None:
                raise ValueError("Product not found.")

            quantity = Decimal(quantity)

            current_stock = Decimal(str(product.current_stock))

            if current_stock < quantity:
                raise ValueError(
                    f"Insufficient stock. Available stock: "
                    f"{current_stock} {product.unit}."
                )

            unit_price = Decimal(str(product.selling_price))

            total_amount = quantity * unit_price

            previous_stock = current_stock

            new_stock = previous_stock - quantity

            # Create Sale
            sale = Sale(
                total_amount=total_amount,
                status="COMPLETED"
            )

            self.repository.create_sale(sale)

            # Create Sale Item
            sale_item = SaleItem(
                sale_id=sale.id,
                product_id=product.id,
                quantity=quantity,
                unit_price=unit_price,
                total_amount=total_amount
            )

            self.repository.create_sale_item(sale_item)

            # Update Product Inventory
            product.current_stock = new_stock

            # Synchronize low stock reminder
            reminder_service = ReminderService(self.db)

            reminder_service.sync_low_stock_reminder(
                product
            )

            # Create Inventory Transaction
            inventory_transaction = InventoryTransaction(
                product_id=product.id,
                transaction_type="SALE",
                quantity=quantity,
                previous_stock=previous_stock,
                new_stock=new_stock,
                reason="Product sold",
                reference_id=sale.id
            )

            self.repository.create_inventory_transaction(
                inventory_transaction
            )

            # Commit all changes together
            self.db.commit()

            # Refresh persisted values
            self.db.refresh(sale)
            self.db.refresh(product)

            return {
                "sale_id": sale.id,
                "product_id": product.id,
                "product_name": product.name,
                "quantity_sold": quantity,
                "unit_price": unit_price,
                "total_amount": total_amount,
                "previous_stock": previous_stock,
                "new_stock": product.current_stock,
                "status": sale.status,
                "created_at": sale.created_at
            }

        except Exception:
            self.db.rollback()
            raise

    def get_daily_sales_summary(self, target_date: date = None):

        if target_date is None:
            target_date = date.today()

        start_datetime = datetime.combine(
            target_date,
            time.min
        )

        end_datetime = start_datetime + timedelta(days=1)

        total_sales = self.repository.get_daily_sales_count(
            start_datetime,
            end_datetime
        )

        total_revenue = self.repository.get_daily_sales_revenue(
            start_datetime,
            end_datetime
        )

        total_items_sold = self.repository.get_daily_items_sold(
            start_datetime,
            end_datetime
        )

        products = self.repository.get_daily_product_summary(
            start_datetime,
            end_datetime
        )

        return {
            "date": target_date,
            "total_sales": total_sales,
            "total_revenue": total_revenue,
            "total_items_sold": total_items_sold,
            "products": [
                {
                    "product_name": product.product_name,
                    "quantity_sold": product.quantity_sold,
                    "revenue": product.revenue
                }
                for product in products
            ]
        }
