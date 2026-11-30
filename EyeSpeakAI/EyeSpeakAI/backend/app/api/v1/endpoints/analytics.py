"""FastAPI REST Endpoints for Caregiver Communication System Analytics."""

from typing import Any, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.analytics.schemas import CommunicationMetricsSummary
from app.analytics.service import analytics_service
from app.db.session import get_db

router = APIRouter()


@router.get("/summary", response_model=Dict[str, Any], summary="Get Patient Analytics Summary")
def get_patient_analytics_summary(
    patient_id: int = 1,
    db: Session = Depends(get_db),
):
    """Retrieve communication system performance metrics and usage frequencies for caregiver charts."""
    summary = analytics_service.compute_patient_analytics(db, patient_id=patient_id)
    return summary.__dict__
