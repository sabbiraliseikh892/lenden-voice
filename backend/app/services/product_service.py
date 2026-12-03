from sqlalchemy.orm import Session

from app.repositories.product_repository import ProductRepository


class ProductService:

    def __init__(self, db: Session):
        self.repository = ProductRepository(db)

    def get_all_products(self):
        return self.repository.get_all()

    def get_product_by_id(self, product_id):
        return self.repository.get_by_id(product_id)

    def search_products(self, query: str):
        return self.repository.search(query)