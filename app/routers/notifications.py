# app/routers/notifications.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone  # <- IMPORTANTE
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.post("/segments", response_model=schemas.SegmentOut)
def create_segment(payload: schemas.SegmentCreate, db: Session = Depends(get_db)):
    seg = models.Segment(**payload.model_dump())
    db.add(seg)
    db.commit()
    db.refresh(seg)
    return seg

@router.get("/segments", response_model=List[schemas.SegmentOut])
def list_segments(db: Session = Depends(get_db)):
    return db.query(models.Segment).order_by(models.Segment.id.desc()).all()

@router.post("/", response_model=schemas.NotificationOut)
def create_notification(payload: schemas.NotificationCreate, db: Session = Depends(get_db)):
    notif = models.Notification(
        member_id=payload.member_id,
        segment_id=payload.segment_id,
        channel=models.NotifyChannel(payload.channel),
        subject=payload.subject,
        body=payload.body,
        payload=payload.payload,
        scheduled_for=payload.scheduled_for
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif

@router.post("/{notification_id}/mark-sent", response_model=schemas.NotificationOut)
def mark_sent(notification_id: int, db: Session = Depends(get_db)):
    n = db.get(models.Notification, notification_id)
    if not n:
        raise HTTPException(404, "No encontrado")
    n.sent_at = datetime.now(timezone.utc)  # ahora Pylance no se queja
    db.commit()
    db.refresh(n)
    return n
