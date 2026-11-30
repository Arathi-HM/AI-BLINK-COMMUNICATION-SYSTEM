"""SQLAlchemy model for Eye Blink Events."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.session import Session


class BlinkEvent(Base, TimestampMixin):
    """Record of individual blink events, durations, and intentional classification."""

    __tablename__ = "blink_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
    )

    blink_type: Mapped[str] = mapped_column(String(30), nullable=False)  # intentional, involuntary, prolonged
    is_intentional: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    duration_ms: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    peak_closed_ear: Mapped[float] = mapped_column(Float, nullable=False)
    left_ear: Mapped[float] = mapped_column(Float, nullable=False)
    right_ear: Mapped[float] = mapped_column(Float, nullable=False)

    # Relationship
    session: Mapped["Session"] = relationship(
        "Session",
        back_populates="blink_events",
    )

    def __repr__(self) -> str:
        return f"<BlinkEvent(id={self.id}, type='{self.blink_type}', duration={self.duration_ms:.1f}ms)>"
