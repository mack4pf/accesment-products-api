from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.product import Product, ProductCreate, ProductUpdate
from app.services.product import ProductService

router = APIRouter()

@router.get("/", response_model=List[Product])
def list_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all products in the catalog."""
    service = ProductService(db)
    return service.get_all(skip=skip, limit=limit)

@router.get("/{product_id}", response_model=Product)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get details for a specific product."""
    service = ProductService(db)
    product = service.get_by_id(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return product

@router.post("/", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(product_in: ProductCreate, db: Session = Depends(get_db)):
    """Create a new product in the catalog."""
    service = ProductService(db)
    return service.create(product_in)

@router.put("/{product_id}", response_model=Product)
def update_product(product_id: int, product_in: ProductUpdate, db: Session = Depends(get_db)):
    """Update details of an existing product."""
    service = ProductService(db)
    product = service.update(product_id, product_in)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return product

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product from the catalog."""
    service = ProductService(db)
    success = service.delete(product_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return None
