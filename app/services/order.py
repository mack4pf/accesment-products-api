from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Optional
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.schemas.order import OrderCreate
from app.repositories.order import OrderRepository
from fastapi import HTTPException, status

class OrderService:
    def __init__(self, db: Session):
        self.db = db
        self.order_repository = OrderRepository(db)

    def place_order(self, order_in: OrderCreate) -> Order:
        """
        Processes an order with stock validation to prevent overselling.
        
        This uses a standard SQLAlchemy transaction block.
        To handle concurrency, we query for products and update their stock.
        In SQLite, the transaction (especially with BEGIN IMMEDIATE) ensures 
        that only one process can write to the database.
        """
        try:
            # We explicitly start a transaction implicitly via the session
            total_amount = 0.0
            order_items_data = []

            # Loop through requested items and validate stock/price
            for item_in in order_in.items:
                # SELECT ... WITH FOR UPDATE would be better in Postgres, 
                # but for SQLite it handles locking at the DB level during a write transaction.
                db_product = self.db.query(Product).filter(Product.id == item_in.product_id).with_for_update().first()
                if not db_product:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Product with ID {item_in.product_id} not found"
                    )

                if db_product.stock_quantity < item_in.quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Insufficient stock for {db_product.name}. Requested: {item_in.quantity}, Available: {db_product.stock_quantity}"
                    )

                # Update stock
                db_product.stock_quantity -= item_in.quantity
                
                # Calculate total for this item
                item_total = db_product.price * item_in.quantity
                total_amount += item_total
                
                # Store item details for insertion
                order_items_data.append({
                    "product_id": item_in.product_id,
                    "quantity": item_in.quantity,
                    "unit_price": db_product.price
                })

            # Create the order and items
            db_order = Order(total_amount=total_amount)
            self.db.add(db_order)
            self.db.flush()  # Get order ID
            
            for item_data in order_items_data:
                db_item = OrderItem(order_id=db_order.id, **item_data)
                self.db.add(db_item)
            
            # Commit the whole transaction
            self.db.commit()
            self.db.refresh(db_order)
            return db_order

        except Exception as e:
            # Explicit rollback on any error
            self.db.rollback()
            if isinstance(e, HTTPException):
                raise e
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Could not place order: {str(e)}"
            )

    def delete(self, order_id: int) -> bool:
        """Deletes an order and restores stock for its items."""
        try:
            db_order = self.get_by_id(order_id)
            if not db_order:
                return False

            # Restore stock
            for item in db_order.items:
                db_product = self.db.query(Product).filter(Product.id == item.product_id).with_for_update().first()
                if db_product:
                    db_product.stock_quantity += item.quantity
            
            # Now delete the order (cascading deletes for OrderItem)
            self.db.delete(db_order)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Could not delete order: {str(e)}"
            )

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        return self.order_repository.get_all(skip=skip, limit=limit)

    def get_by_id(self, order_id: int) -> Optional[Order]:
        return self.order_repository.get_by_id(order_id)
