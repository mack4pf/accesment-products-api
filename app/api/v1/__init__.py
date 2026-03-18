from fastapi import APIRouter
from app.api.v1.endpoints import product, order

api_router = APIRouter()
api_router.include_router(product.router, prefix="/products", tags=["products"])
api_router.include_router(order.router, prefix="/orders", tags=["orders"])
