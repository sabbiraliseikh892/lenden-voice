from app.repositories.inventory_transaction_repository import (
    InventoryTransactionRepository
)


class InventoryTransactionService:

    def __init__(self, db):
        self.repository = InventoryTransactionRepository(db)

    @staticmethod
    def format_transaction(result):

        transaction, product_name = result

        return {
            "transaction_id": transaction.id,

            "product_id": transaction.product_id,
            "product_name": product_name,

            "transaction_type": transaction.transaction_type,
            "quantity": transaction.quantity,

            "previous_stock": transaction.previous_stock,
            "new_stock": transaction.new_stock,

            "reason": transaction.reason,
            "reference_id": transaction.reference_id,

            "created_at": transaction.created_at
        }

    def get_all_transactions(self):

        transactions = self.repository.get_all_transactions()

        return [
            self.format_transaction(transaction)
            for transaction in transactions
        ]

    def get_transactions_by_product(self, product_id):

        transactions = self.repository.get_transactions_by_product(
            product_id
        )

        return [
            self.format_transaction(transaction)
            for transaction in transactions
        ]

    def get_recent_transactions(self, limit: int = 10):

        transactions = self.repository.get_recent_transactions(
            limit
        )

        return [
            self.format_transaction(transaction)
            for transaction in transactions
        ]