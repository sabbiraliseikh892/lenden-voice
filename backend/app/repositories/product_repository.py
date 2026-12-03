from sqlalchemy.orm import Session

from app.models import Product


class ProductRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self):
        return (
            self.db.query(Product)
            .order_by(Product.name)
            .all()
        )

    def get_by_id(self, product_id):
        return (
            self.db.query(Product)
            .filter(Product.id == product_id)
            .first()
        )

    def search(self, query: str):
        return (
            self.db.query(Product)
            .filter(Product.name.ilike(f"%{query}%"))
            .order_by(Product.name)
            .all()
        )