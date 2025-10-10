from time import timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, date
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/payments", tags=["payments"])

@router.post("/", response_model=schemas.PaymentOut)
def create_payment(payload: schemas.PaymentCreate, db: Session = Depends(get_db)):
    user = db.get(models.User, payload.member_id)
    if not user:
        raise HTTPException(400, "member_id inválido")
    p = models.Payment(
        member_id=payload.member_id,
        amount_cents=payload.amount_cents,
        currency=payload.currency,
        method=payload.method,
        status=models.PaymentStatus.pending,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

@router.post("/{payment_id}/simulate", response_model=schemas.PaymentOut)
def simulate_payment(payment_id: int, db: Session = Depends(get_db)):
    p = db.get(models.Payment, payment_id)
    if not p:
        raise HTTPException(404, "Pago no encontrado")
    if p.status == models.PaymentStatus.paid:
        return p
    p.status = models.PaymentStatus.paid
    p.paid_at = datetime.now(timezone.utc) # type: ignore
    db.commit()

    # Generar factura simple
    subtotal = p.amount_cents
    tax = 0
    total = subtotal + tax
    inv = models.Invoice(
        member_id=p.member_id,
        payment_id=p.id,
        number=f"INV-{p.id:06d}",
        status=models.InvoiceStatus.paid,
        subtotal_cents=subtotal,
        tax_cents=tax,
        total_cents=total,
        currency=p.currency,
        issued_at=datetime.utcnow(),
        due_date=date.today(),
        pdf_url=None,
    )
    db.add(inv)
    db.commit()
    return p
