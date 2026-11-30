"""Repository for Emergency Communication Events."""

from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.emergency_event import EmergencyEvent


class EmergencyRepository(BaseRepository[EmergencyEvent]):
    """Data access layer for EmergencyEvent records."""

    def __init__(self):
        super().__init__(EmergencyEvent)

    def log_emergency_event(
        self,
        db: Session,
        patient_id: int,
        alert_code: str,
        emergency_type: str,
        message: str,
        gaze_confidence: float = 0.0,
        blink_confidence: float = 0.0,
    ) -> EmergencyEvent:
        """Persist explicit patient emergency selection."""
        event = EmergencyEvent(
            alert_code=alert_code,
            patient_id=patient_id,
            emergency_type=emergency_type,
            message=message,
            gaze_confidence=gaze_confidence,
            blink_confidence=blink_confidence,
            acknowledged=False,
        )
        return self.create(db, event)

    def acknowledge_event(
        self,
        db: Session,
        alert_code: str,
        caregiver_id: Optional[int] = None,
    ) -> Optional[EmergencyEvent]:
        """Mark emergency alert as acknowledged by caregiver."""
        event = db.query(EmergencyEvent).filter(EmergencyEvent.alert_code == alert_code).first()
        if not event:
            return None

        now = datetime.now(timezone.utc)
        event.acknowledged = True
        event.acknowledged_at = now
        event.caregiver_id = caregiver_id
        if event.created_at:
            # compute response time in seconds safely handling naive/aware datetimes
            created_at = event.created_at.replace(tzinfo=timezone.utc) if event.created_at.tzinfo is None else event.created_at
            event.response_time_seconds = max(0.0, (now - created_at).total_seconds())

        db.commit()
        db.refresh(event)
        return event

    def get_active(self, db: Session) -> List[EmergencyEvent]:
        """Retrieve all currently unacknowledged emergency alerts."""
        return (
            db.query(EmergencyEvent)
            .filter(EmergencyEvent.acknowledged == False)
            .order_by(EmergencyEvent.id.desc())
            .all()
        )

    def get_history(self, db: Session, limit: int = 50) -> List[EmergencyEvent]:
        """Retrieve recent historical emergency alerts."""
        return (
            db.query(EmergencyEvent)
            .order_by(EmergencyEvent.id.desc())
            .limit(limit)
            .all()
        )


emergency_repo = EmergencyRepository()
