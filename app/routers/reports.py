from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import date
from ..database import get_db
from .. import models

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/morosity")
def morosity(db: Session = Depends(get_db)):
    # Facturas emitidas o vencidas con due_date < hoy y no pagadas
    q = (
        db.query(
            models.Invoice.member_id,
            models.User.full_name,
            models.User.email,
            models.Invoice.currency,
        )
        .join(models.User, models.User.id == models.Invoice.member_id)
        .filter(
            models.Invoice.status.in_([models.InvoiceStatus.issued, models.InvoiceStatus.overdue]),
            models.Invoice.due_date != None,
            models.Invoice.due_date < date.today()
        )
    )
    rows = q.all()
    # En producción puedes agrupar y sumar totales; aquí lista simple
    return [
        {
            "member_id": r.member_id,
            "full_name": r.full_name,
            "email": r.email,
            "currency": r.currency,
        }
        for r in rows
    ]
