from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/evaluations", tags=["evaluations"])

@router.post("/", response_model=schemas.EvaluationOut)
def create_evaluation(payload: schemas.EvaluationCreate, db: Session = Depends(get_db)):
    if not db.get(models.User, payload.member_id):
        raise HTTPException(400, "member_id inválido")
    if payload.evaluator_id and not db.get(models.User, payload.evaluator_id):
        raise HTTPException(400, "evaluator_id inválido")

    ev = models.Evaluation(
        member_id=payload.member_id,
        evaluator_id=payload.evaluator_id,
        eval_date=payload.eval_date,
        notes=payload.notes
    )
    db.add(ev)
    db.flush()  # para tener ev.id

    for m in payload.metrics:
        db.add(models.EvaluationMetric(
            evaluation_id=ev.id,
            metric=m.metric,
            value=m.value,
            unit=m.unit
        ))
    db.commit()
    db.refresh(ev)
    return ev

@router.get("/", response_model=List[schemas.EvaluationOut])
def list_evaluations(member_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(models.Evaluation)
    if member_id:
        q = q.filter(models.Evaluation.member_id == member_id)
    return q.order_by(models.Evaluation.id.desc()).all()
