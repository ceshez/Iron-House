from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/invoices", tags=["invoices"])

@router.get("/", response_model=List[schemas.InvoiceOut])
def list_invoices(member_id: int | None = None, status: schemas.InvoiceStatus | None = None, db: Session = Depends(get_db)):
    q = db.query(models.Invoice)
    if member_id is not None:
        q = q.filter(models.Invoice.member_id == member_id)
    if status is not None:
        q = q.filter(models.Invoice.status == models.InvoiceStatus(status))
    return q.order_by(models.Invoice.id.desc()).all()

@router.post("/", response_model=schemas.InvoiceOut)
def create_invoice(payload: schemas.InvoiceCreate, db: Session = Depends(get_db)):
    inv = models.Invoice(
        member_id=payload.member_id,
        payment_id=payload.payment_id,
        subtotal_cents=payload.subtotal_cents,
        tax_cents=payload.tax_cents,
        total_cents=payload.total_cents,
        currency=payload.currency,
        status=models.InvoiceStatus.issued,
        number=None
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)
    return inv
