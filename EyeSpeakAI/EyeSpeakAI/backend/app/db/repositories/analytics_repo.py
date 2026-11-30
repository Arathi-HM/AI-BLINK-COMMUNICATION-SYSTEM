"""Repository for Assistive Communication Analytics."""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.analytics import Analytics


class AnalyticsRepository(BaseRepository[Analytics]):
    """Data access layer for Analytics records."""

    def __init__(self):
        super().__init__(Analytics)

    def record_or_update_daily(
        self,
        db: Session,
        patient_id: int,
        date_str: str,
        add_sessions: int = 1,
        add_active_seconds: float = 0.0,
        add_messages: int = 0,
        add_blinks: int = 0,
        add_emergencies: int = 0,
        gaze_confidence: float = 0.0,
    ) -> Analytics:
        """Create or update daily aggregated analytics."""
        record = (
            db.query(Analytics)
            .filter(Analytics.patient_id == patient_id, Analytics.date == date_str)
            .first()
        )

        if not record:
            record = Analytics(
                patient_id=patient_id,
                date=date_str,
                total_sessions_count=add_sessions,
                total_active_seconds=add_active_seconds,
                total_messages_composed=add_messages,
                total_intentional_blinks=add_blinks,
                total_emergencies_triggered=add_emergencies,
                average_gaze_confidence=gaze_confidence,
            )
            return self.create(db, record)

        # Update existing record
        record.total_sessions_count += add_sessions
        record.total_active_seconds += add_active_seconds
        record.total_messages_composed += add_messages
        record.total_intentional_blinks += add_blinks
        record.total_emergencies_triggered += add_emergencies
        if gaze_confidence > 0:
            record.average_gaze_confidence = (record.average_gaze_confidence + gaze_confidence) / 2.0

        db.commit()
        db.refresh(record)
        return record


analytics_repo = AnalyticsRepository()
