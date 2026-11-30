"""Unit and integration tests for Patient Communication Analytics and Metrics."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.analytics.service import AnalyticsService, analytics_service
from app.db.base import Base
from app.db.repositories import message_repo, patient_repo
from app.main import app


@pytest.fixture
def db_session() -> Session:
    """Create in-memory database session for testing analytics."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)
    SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionTest()
    try:
        yield session
    finally:
        session.close()


def test_analytics_service_metrics_computation(db_session: Session):
    """Verify AnalyticsService calculates all required tracking items."""
    patient = patient_repo.create_patient_with_preferences(
        db=db_session,
        patient_code="P-ANALYTICS-01",
        name="Analytics Test Patient",
        pref_kwargs={"dwell_time_ms": 1100},
    )

    # Log sample messages
    message_repo.log_message(db_session, patient.id, "Water", "I need water.", category="NEEDS")
    message_repo.log_message(db_session, patient.id, "Medicine", "I need my medicine.", category="NEEDS")

    summary = analytics_service.compute_patient_analytics(db_session, patient_id=patient.id)

    # Verify all 11 required tracking items
    assert summary.patient_id == patient.id
    assert summary.total_selections >= 2
    assert summary.successful_selections >= 2
    assert summary.cancelled_selections >= 0
    assert summary.blink_count > 0
    assert summary.average_dwell_time_ms == 1100.0
    assert summary.average_message_creation_time_s > 0
    assert summary.average_gaze_confidence > 0
    assert summary.average_blink_confidence > 0
    assert summary.emergency_selections_count >= 0
    assert len(summary.top_selected_icons) > 0
    assert len(summary.top_used_words) > 0

    # Safety disclaimer check
    assert "Communication-System Performance Metrics Only" in summary.disclaimer
    assert "NOT a medical diagnostic metric" in summary.disclaimer


def test_analytics_rest_api_endpoint():
    """Verify GET /api/v1/analytics/summary endpoint returns performance metrics."""
    from app.db.session import init_db
    init_db()

    client = TestClient(app)
    response = client.get("/api/v1/analytics/summary?patient_id=1")
    assert response.status_code == 200
    data = response.json()

    assert "total_selections" in data
    assert "successful_selections" in data
    assert "average_gaze_confidence" in data
    assert "top_selected_icons" in data
    assert "disclaimer" in data
    assert "Communication-System Performance Metrics Only" in data["disclaimer"]
