from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas

router = APIRouter(
    prefix="/api/refunds",
    tags=["Refunds"]
)

@router.get("/{refund_id}", response_model=schemas.RefundResponse)
def read_refund(refund_id: str, db: Session = Depends(get_db)):
    db_refund = crud.get_refund(db, refund_id)
    if not db_refund:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Refund record with ID {refund_id} not found."
        )
    return db_refund

@router.get("/order/{order_id}", response_model=schemas.RefundResponse)
def read_refund_by_order(order_id: str, db: Session = Depends(get_db)):
    db_refund = crud.get_refund_by_order(db, order_id)
    if not db_refund:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No refund record found associated with Order ID {order_id}."
        )
    return db_refund
