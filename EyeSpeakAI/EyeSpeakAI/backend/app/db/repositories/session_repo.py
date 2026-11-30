"""Repository for Session management, BlinkEvent logging, and GazeEvent logging."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session as DBSession

from app.db.repositories.base import BaseRepository
from app.models.blink_event import BlinkEvent
from app.models.gaze_event import GazeEvent
from app.models.session import Session


class SessionRepository(BaseRepository[Session]):
    """Data access layer for Session records, BlinkEvents, and GazeEvents."""

    def __init__(self):
        super().__init__(Session)

    def start_session(self, db: DBSession, patient_id: int) -> Session:
        """Start a new communication tracking session."""
        session = Session(
            session_uuid=f"sess-{uuid.uuid4().hex[:12]}",
            patient_id=patient_id,
            started_at=datetime.now(timezone.utc),
            is_active=True,
        )
        return self.create(db, session)

    def end_session(
        self,
        db: DBSession,
        session_id: int,
        total_selections: int = 0,
        total_blinks: int = 0,
        total_emergencies: int = 0,
    ) -> Optional[Session]:
        """Finalize and close an active session."""
        session = self.get(db, session_id)
        if not session:
            return None

        now = datetime.now(timezone.utc)
        session.ended_at = now
        started_at = session.started_at.replace(tzinfo=timezone.utc) if session.started_at.tzinfo is None else session.started_at
        session.duration_seconds = max(0.0, (now - started_at).total_seconds())
        session.total_selections = total_selections
        session.total_blinks = total_blinks
        session.total_emergencies = total_emergencies
        session.is_active = False

        db.commit()
        db.refresh(session)
        return session

    def log_blink_event(
        self,
        db: DBSession,
        session_id: int,
        blink_type: str,
        is_intentional: bool,
        duration_ms: float,
        confidence: float,
        peak_closed_ear: float,
        left_ear: float,
        right_ear: float,
    ) -> BlinkEvent:
        """Log an atomic blink event."""
        event = BlinkEvent(
            session_id=session_id,
            blink_type=blink_type,
            is_intentional=is_intentional,
            duration_ms=duration_ms,
            confidence=confidence,
            peak_closed_ear=peak_closed_ear,
            left_ear=left_ear,
            right_ear=right_ear,
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event

    def log_gaze_event(
        self,
        db: DBSession,
        session_id: int,
        norm_x: float,
        norm_y: float,
        screen_x: int,
        screen_y: int,
        confidence: float,
        fixation_state: str,
        focused_item_id: Optional[str] = None,
        dwell_progress: float = 0.0,
    ) -> GazeEvent:
        """Log a periodic gaze tracking sample."""
        event = GazeEvent(
            session_id=session_id,
            norm_x=norm_x,
            norm_y=norm_y,
            screen_x=screen_x,
            screen_y=screen_y,
            confidence=confidence,
            fixation_state=fixation_state,
            focused_item_id=focused_item_id,
            dwell_progress=dwell_progress,
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event


session_repo = SessionRepository()
