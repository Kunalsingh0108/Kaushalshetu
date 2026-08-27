from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.deps import get_current_user
from app.core.permissions import UserRole
from app.database.connection import get_db
from app.models.user import User
from app.models.trainee import Trainee
from app.models.employment import Employment
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/ml", tags=["Machine Learning"])


class EmploymentPredictionRequest(BaseModel):
    trainee_id: int


class RetentionPredictionRequest(BaseModel):
    trainee_id: int


class PredictionResponse(BaseModel):
    trainee_id: int
    trainee_code: str
    prediction: str
    probability: float
    confidence: str
    is_prediction: bool = True
    disclaimer: str = "This is a prediction based on historical patterns and should not be treated as a guarantee."


@router.post("/predict/employment")
def predict_employment(
    data: EmploymentPredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trainee = db.query(Trainee).filter(Trainee.id == data.trainee_id).first()
    if not trainee:
        raise HTTPException(status_code=404, detail="Trainee not found")

    # Simple heuristic prediction (in production, this would use trained ML model)
    # Base probability from programme placement rate
    from sqlalchemy import func
    programme_total = db.query(func.count(Trainee.id)).filter(Trainee.programme_id == trainee.programme_id).scalar()
    programme_employed = db.query(func.count(Trainee.id)).filter(
        Trainee.programme_id == trainee.programme_id, Trainee.status == "EMPLOYED"
    ).scalar()
    base_prob = (programme_employed / programme_total) if programme_total else 0.5

    # Adjustments
    if trainee.status == "EMPLOYED":
        return PredictionResponse(
            trainee_id=trainee.id,
            trainee_code=trainee.trainee_code,
            prediction="EMPLOYED",
            probability=1.0,
            confidence="already_employed",
        )

    if trainee.status in ["COMPLETED", "CERTIFIED"]:
        adjusted = min(0.95, base_prob * 1.2)
    elif trainee.status == "TRAINING":
        adjusted = base_prob * 0.8
    else:
        adjusted = base_prob * 0.5

    probability = round(adjusted, 3)
    if probability >= 0.7:
        prediction = "LIKELY_EMPLOYED"
        confidence = "high"
    elif probability >= 0.4:
        prediction = "POSSIBLY_EMPLOYED"
        confidence = "medium"
    else:
        prediction = "UNLIKELY_EMPLOYED"
        confidence = "low"

    return PredictionResponse(
        trainee_id=trainee.id,
        trainee_code=trainee.trainee_code,
        prediction=prediction,
        probability=probability,
        confidence=confidence,
    )


@router.post("/predict/retention")
def predict_retention(
    data: RetentionPredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trainee = db.query(Trainee).filter(Trainee.id == data.trainee_id).first()
    if not trainee:
        raise HTTPException(status_code=404, detail="Trainee not found")

    if trainee.status != "EMPLOYED":
        return PredictionResponse(
            trainee_id=trainee.id,
            trainee_code=trainee.trainee_code,
            prediction="NOT_EMPLOYED",
            probability=0.0,
            confidence="not_applicable",
        )

    # Heuristic retention prediction
    from sqlalchemy import func
    from app.models.employment import EmploymentFollowup
    programme_total = db.query(func.count(Trainee.id)).filter(Trainee.programme_id == trainee.programme_id).scalar()
    programme_retained = db.query(func.count(EmploymentFollowup.id)).filter(
        EmploymentFollowup.trainee_id == trainee.id,
        EmploymentFollowup.followup_type == "180DAY",
        EmploymentFollowup.is_retained == 1,
    ).scalar()

    # If already has retention data, use it
    if programme_retained > 0:
        return PredictionResponse(
            trainee_id=trainee.id,
            trainee_code=trainee.trainee_code,
            prediction="RETAINED",
            probability=1.0,
            confidence="data_available",
        )

    # Base retention rate
    base_retention = 0.65  # Industry average

    # Adjust based on programme performance
    programme_followups = db.query(EmploymentFollowup).join(Trainee).filter(
        Trainee.programme_id == trainee.programme_id
    ).all()
    if programme_followups:
        retained = sum(1 for f in programme_followups if f.is_retained == 1)
        base_retention = retained / len(programme_followups)

    probability = round(min(0.95, base_retention * 1.1), 3)
    if probability >= 0.7:
        prediction = "LIKELY_RETAINED"
        confidence = "high"
    elif probability >= 0.4:
        prediction = "POSSIBLY_RETAINED"
        confidence = "medium"
    else:
        prediction = "AT_RISK"
        confidence = "low"

    return PredictionResponse(
        trainee_id=trainee.id,
        trainee_code=trainee.trainee_code,
        prediction=prediction,
        probability=probability,
        confidence=confidence,
    )
