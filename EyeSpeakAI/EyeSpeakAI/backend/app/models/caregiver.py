"""SQLAlchemy model for Caregivers and Medical Staff."""

from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.emergency_event import EmergencyEvent
    from app.models.patient import Patient


class Caregiver(Base, TimestampMixin):
    """Caregiver or medical attendant monitoring patient communication."""

    __tablename__ = "caregivers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="Caregiver", nullable=False)
    contact_number: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    patients: Mapped[List["Patient"]] = relationship(
        "Patient",
        back_populates="caregiver",
    )
    acknowledged_emergencies: Mapped[List["EmergencyEvent"]] = relationship(
        "EmergencyEvent",
        back_populates="caregiver",
    )

    def __repr__(self) -> str:
        return f"<Caregiver(id={self.id}, name='{self.name}', role='{self.role}')>"
