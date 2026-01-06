"""
Commerce API for live stream shopping functionality.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import models
from app.dependencies import get_db
from app.schemas.common import Order, OrderCreate, Product, ProductCreate

router = APIRouter()


# ========== Product Management ==========
@router.get("/products", response_model=List[Product])
def list_products(db: Session = Depends(get_db)):
    """List all available products."""
    products = db.query(models.Product).all()
    return products


@router.post("/products", response_model=Product)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    """Create a new product."""
    product = models.Product(**payload.dict())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get product details."""
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@router.patch("/products/{product_id}", response_model=Product)
def update_product(product_id: int, payload: ProductCreate, db: Session = Depends(get_db)):
    """Update product details."""
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    
    db.commit()
    db.refresh(product)
    return product


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product."""
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    db.delete(product)
    db.commit()


# ========== Order Management ==========
@router.get("/orders", response_model=List[Order])
def list_orders(session_id: int = None, db: Session = Depends(get_db)):
    """List orders, optionally filtered by session."""
    query = db.query(models.Order)
    if session_id:
        query = query.filter(models.Order.session_id == session_id)
    orders = query.order_by(models.Order.created_at.desc()).all()
    return orders


@router.post("/orders", response_model=Order)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    """Create a new order."""
    # Validate session and product exist
    session = db.query(models.LiveSession).filter(models.LiveSession.id == payload.session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Live session not found")
    
    product = db.query(models.Product).filter(models.Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    order = models.Order(**payload.dict())
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get order details."""
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@router.patch("/orders/{order_id}", response_model=Order)
def update_order_status(order_id: int, status_update: dict, db: Session = Depends(get_db)):
    """Update order status."""
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    
    if "status" in status_update:
        order.status = status_update["status"]
    
    db.commit()
    db.refresh(order)
    return order


# ========== Live Stream Product Management ==========
@router.post("/sessions/{session_id}/products/{product_id}")
def add_product_to_session(session_id: int, product_id: int, db: Session = Depends(get_db)):
    """Add a product to a live session."""
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Live session not found")
    
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if product not in session.products:
        session.products.append(product)
        db.commit()
    
    return {"message": "Product added to session"}


@router.delete("/sessions/{session_id}/products/{product_id}")
def remove_product_from_session(session_id: int, product_id: int, db: Session = Depends(get_db)):
    """Remove a product from a live session."""
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Live session not found")
    
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if product in session.products:
        session.products.remove(product)
        db.commit()
    
    return {"message": "Product removed from session"}


@router.get("/sessions/{session_id}/products", response_model=List[Product])
def get_session_products(session_id: int, db: Session = Depends(get_db)):
    """Get all products for a live session."""
    session = db.query(models.LiveSession).filter(models.LiveSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Live session not found")
    
    return session.products
