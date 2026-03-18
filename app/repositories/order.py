from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.order import Order, OrderItem
from app.models.product import Product

class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        return self.db.query(Order).offset(skip).limit(limit).all()

    def get_by_id(self, order_id: int) -> Optional[Order]:
        return self.db.query(Order).filter(Order.id == order_id).first()

    def create(self, order_data: dict, order_items_data: List[dict]) -> Order:
        """
        Creates an order with its items in a single transaction.
        Expects order_data and items already validated.
        
        Args:
            order_data: {'total_amount': ...}
            order_items_data: [{'product_id': ..., 'quantity': ..., 'unit_price': ...}]
            
        Returns:
            The created Order instance.
        """
        db_order = Order(**order_data)
        self.db.add(db_order)
        self.db.flush()  # Get order ID
        
        for item_data in order_items_data:
            db_item = OrderItem(order_id=db_order.id, **item_data)
            self.db.add(db_item)
        
    def delete(self, order_id: int) -> bool:
        """Deletes an order by its ID."""
        db_order = self.get_by_id(order_id)
        if db_order:
            self.db.delete(db_order)
            self.db.commit()
            return True
        return False
