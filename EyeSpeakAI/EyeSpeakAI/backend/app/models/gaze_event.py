"""SQLAlchemy model for Gaze Tracking Events."""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.session import Session


class GazeEvent(Base, TimestampMixin):
    """Periodic record of gaze coordinates, fixation status, and focused communication targets."""

    __tablename__ = "gaze_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
    )

    norm_x: Mapped[float] = mapped_column(Float, nullable=False)
    norm_y: Mapped[float] = mapped_column(Float, nullable=False)
    screen_x: Mapped[int] = mapped_column(Integer, nullable=False)
    screen_y: Mapped[int] = mapped_column(Integer, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    fixation_state: Mapped[str] = mapped_column(String(30), nullable=False)  # fixated, transiting, unstable, lost

    focused_item_id: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    dwell_progress: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationship
    session: Mapped["Session"] = relationship(
        "Session",
        back_populates="gaze_events",
    )

    def __repr__(self) -> str:
        return f"<GazeEvent(id={self.id}, pos=({self.norm_x:.2f}, {self.norm_y:.2f}), fix='{self.fixation_state}')>"
