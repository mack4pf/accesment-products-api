"""
Pydantic schemas for order request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from typing import List, Optional
from app.schemas.product import Product

class OrderItemBase(BaseModel):
    """Base order item schema."""
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0, description="Quantity must be at least 1")

class OrderItemCreate(OrderItemBase):
    """Schema for creating an order item."""
    pass

class OrderItem(OrderItemBase):
    """Schema for order item response."""
    id: int
    order_id: int
    unit_price: float
    product: Optional[Product] = None
    
    model_config = ConfigDict(from_attributes=True)

class OrderBase(BaseModel):
    """Base order schema."""
    pass

class OrderCreate(BaseModel):
    """Schema for creating a new order."""
    items: List[OrderItemCreate] = Field(..., min_length=1)
    
    @field_validator('items')
    @classmethod
    def validate_unique_products(cls, items):
        """Ensure no duplicate products in the same order."""
        product_ids = [item.product_id for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise ValueError('Duplicate products in order')
        return items

class Order(OrderBase):
    """Schema for order response."""
    id: int
    total_amount: float
    created_at: datetime
    items: List[OrderItem] = []
    
    model_config = ConfigDict(from_attributes=True)