from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from .. import crud, schemas

router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)

@router.get("", response_model=List[schemas.ProductBase])
def read_products(
    q: Optional[str] = Query(None, description="Search products by name or description"),
    category: Optional[str] = Query(None, description="Filter products by category"),
    db: Session = Depends(get_db)
):
    products = crud.search_products(db, query=q, category=category)
    return products

@router.get("/{product_id}", response_model=schemas.ProductBase)
def read_product(product_id: str, db: Session = Depends(get_db)):
    db_product = crud.get_product(db, product_id)
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found."
        )
    return db_product
