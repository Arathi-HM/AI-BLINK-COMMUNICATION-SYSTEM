"""Repository for Confirmed Patient Messages."""

from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.message import CommunicationMessage


class MessageRepository(BaseRepository[CommunicationMessage]):
    """Data access layer for CommunicationMessage records."""

    def __init__(self):
        super().__init__(CommunicationMessage)

    def log_message(
        self,
        db: Session,
        patient_id: int,
        raw_text: str,
        spoken_text: str,
        category: str = "NEEDS",
        session_id: Optional[int] = None,
        trigger_type: str = "EYE GAZE + BLINK",
        is_emergency: bool = False,
        is_delivered_to_caregiver: bool = True,
        spoken_by_tts: bool = True,
        patient_name: Optional[str] = None,
        patient_email: Optional[str] = None,
        patient_code: Optional[str] = None,
    ) -> CommunicationMessage:
        """Persist confirmed patient message."""
        msg = CommunicationMessage(
            patient_id=patient_id,
            session_id=session_id,
            raw_text=raw_text,
            spoken_text=spoken_text,
            category=category,
            trigger_type=trigger_type,
            is_emergency=is_emergency,
            is_delivered_to_caregiver=is_delivered_to_caregiver,
            delivered_at=datetime.now(timezone.utc) if is_delivered_to_caregiver else None,
            spoken_by_tts=spoken_by_tts,
            patient_name=patient_name,
            patient_email=patient_email,
            patient_code=patient_code,
        )
        return self.create(db, msg)

    def get_patient_messages(
        self,
        db: Session,
        patient_id: Optional[int] = None,
        patient_code: Optional[str] = None,
        limit: int = 100,
    ) -> List[CommunicationMessage]:
        """Retrieve recent message history for patient."""
        query = db.query(CommunicationMessage)
        if patient_id is not None:
            query = query.filter(CommunicationMessage.patient_id == patient_id)
        elif patient_code is not None:
            query = query.filter(CommunicationMessage.patient_code == patient_code)
        return (
            query.order_by(CommunicationMessage.id.desc())
            .limit(limit)
            .all()
        )


message_repo = MessageRepository()
