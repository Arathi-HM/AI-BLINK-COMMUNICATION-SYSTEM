"""Repository for Caregiver staff records."""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.db.repositories.base import BaseRepository
from app.models.caregiver import Caregiver


class CaregiverRepository(BaseRepository[Caregiver]):
    """Data access layer for Caregiver entities."""

    def __init__(self):
        super().__init__(Caregiver)

    def get_active(self, db: Session) -> List[Caregiver]:
        """Retrieve all active caregivers."""
        return db.query(Caregiver).filter(Caregiver.is_active == True).all()

    def get_by_email(self, db: Session, email: Optional[str]) -> Optional[Caregiver]:
        """Retrieve caregiver by case-insensitive normalized email."""
        if not email or not email.strip():
            return None
        from sqlalchemy import func
        clean_email = email.strip().lower()
        return db.query(Caregiver).filter(func.lower(Caregiver.email) == clean_email).first()

    def create_caregiver(
        self,
        db: Session,
        name: str,
        role: str = "Caregiver",
        contact_number: Optional[str] = None,
        email: Optional[str] = None,
    ) -> Caregiver:
        """Create and persist a new caregiver profile with normalized email."""
        clean_email = email.strip().lower() if email else None
        caregiver = Caregiver(
            name=name.strip() if name else "",
            role=role,
            contact_number=contact_number,
            email=clean_email,
            is_active=True,
        )
        return self.create(db, caregiver)


caregiver_repo = CaregiverRepository()
