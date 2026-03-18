from sqlalchemy.orm import Session
from typing import List, Optional
from app.repositories.product import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate
from app.models.product import Product

class ProductService:
    def __init__(self, db: Session):
        self.repository = ProductRepository(db)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Product]:
        return self.repository.get_all(skip=skip, limit=limit)

    def get_by_id(self, product_id: int) -> Optional[Product]:
        return self.repository.get_by_id(product_id)

    def create(self, product_in: ProductCreate) -> Product:
        return self.repository.create(product_in)

    def update(self, product_id: int, product_in: ProductUpdate) -> Optional[Product]:
        return self.repository.update(product_id, product_in)

    def delete(self, product_id: int) -> bool:
        return self.repository.delete(product_id)
