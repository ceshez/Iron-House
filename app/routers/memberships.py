from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/memberships", tags=["memberships"])

@router.post("/", response_model=schemas.MembershipOut)
def create_membership(payload: schemas.MembershipCreate, db: Session = Depends(get_db)):
    user = db.get(models.User, payload.member_id)
    plan = db.get(models.Plan, payload.plan_id)
    if not user or not plan:
        raise HTTPException(400, "member_id/plan_id inválidos")
    # Regla: un socio solo una activa
    active = (
        db.query(models.Membership)
        .filter(models.Membership.member_id == payload.member_id,
                models.Membership.status == models.MembershipStatus.active)
        .first()
    )
    if active:
        raise HTTPException(409, "El socio ya tiene una membresía activa")

    m = models.Membership(
        member_id=payload.member_id,
        plan_id=payload.plan_id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        status=models.MembershipStatus.active,
        auto_renew=payload.auto_renew
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m

@router.get("/", response_model=List[schemas.MembershipOut])
def list_memberships(member_id: int | None = None, status: schemas.MembershipStatus | None = None, db: Session = Depends(get_db)):
    q = db.query(models.Membership)
    if member_id:
        q = q.filter(models.Membership.member_id == member_id)
    if status:
        q = q.filter(models.Membership.status == models.MembershipStatus(status))
    return q.order_by(models.Membership.id.desc()).all()

@router.patch("/{membership_id}", response_model=schemas.MembershipOut)
def update_membership_status(membership_id: int, status: schemas.MembershipStatus, db: Session = Depends(get_db)):
    m = db.get(models.Membership, membership_id)
    if not m:
        raise HTTPException(404, "No encontrada")
    m.status = models.MembershipStatus(status)
    db.commit()
    db.refresh(m)
    return m
