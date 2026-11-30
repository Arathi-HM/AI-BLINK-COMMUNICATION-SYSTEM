"""Comprehensive unit tests for SQLite + SQLAlchemy Database Models and Repositories."""

import json
from datetime import datetime, timezone
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.db.repositories import (
    analytics_repo,
    calibration_repo,
    caregiver_repo,
    emergency_repo,
    message_repo,
    patient_repo,
    session_repo,
)
from app.models import (
    Analytics,
    BlinkEvent,
    Calibration,
    Caregiver,
    CommunicationMessage,
    EmergencyEvent,
    GazeEvent,
    Patient,
    PatientPreference,
    Session as SessionModel,
)


@pytest.fixture
def db_session() -> Session:
    """Create an in-memory SQLite database session for unit testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)

    SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionTest()

    try:
        yield session
    finally:
        session.close()


def test_caregiver_and_patient_creation(db_session: Session):
    """Verify Patient and Caregiver creation with proper foreign key relationships."""
    caregiver = caregiver_repo.create_caregiver(
        db=db_session,
        name="Nurse Joy",
        role="Nurse",
        contact_number="+1-555-0100",
    )
    assert caregiver.id is not None
    assert caregiver.name == "Nurse Joy"

    patient = patient_repo.create_patient_with_preferences(
        db=db_session,
        patient_code="P-TEST-01",
        name="Test Patient 1",
        caregiver_id=caregiver.id,
        pref_kwargs={"dwell_time_ms": 1000},
    )

    assert patient.id is not None
    assert patient.patient_code == "P-TEST-01"
    assert patient.caregiver_id == caregiver.id
    assert patient.preferences is not None
    assert patient.preferences.dwell_time_ms == 1000
    assert len(caregiver.patients) == 1


def test_calibration_profile_repository(db_session: Session):
    """Verify Calibration model persistence and active profile retrieval."""
    patient = patient_repo.create_patient_with_preferences(
        db=db_session,
        patient_code="P-TEST-02",
        name="Test Patient 2",
    )

    coeff_json = json.dumps([[1.0, 0.5], [0.2, 0.8]])
    cal1 = calibration_repo.store_calibration(
        db=db_session,
        patient_id=patient.id,
        calibration_code="cal_001",
        rmse_error=0.08,
        quality_grade="EXCELLENT",
        mapping_coefficients_json=coeff_json,
    )

    assert cal1.is_active is True
    active_profile = calibration_repo.get_active_profile(db_session, patient.id)
    assert active_profile is not None
    assert active_profile.calibration_code == "cal_001"

    # Save second profile (should deactivate previous)
    cal2 = calibration_repo.store_calibration(
        db=db_session,
        patient_id=patient.id,
        calibration_code="cal_002",
        rmse_error=0.05,
        quality_grade="EXCELLENT",
        mapping_coefficients_json=coeff_json,
    )

    assert cal2.is_active is True
    db_session.refresh(cal1)
    assert cal1.is_active is False


def test_session_gaze_and_blink_events(db_session: Session):
    """Verify Session, BlinkEvent, and GazeEvent tracking relationships."""
    patient = patient_repo.create_patient_with_preferences(
        db=db_session,
        patient_code="P-TEST-03",
        name="Test Patient 3",
    )

    # Start Session
    sess = session_repo.start_session(db_session, patient.id)
    assert sess.is_active is True

    # Log Blink Event
    blink = session_repo.log_blink_event(
        db=db_session,
        session_id=sess.id,
        blink_type="intentional",
        is_intentional=True,
        duration_ms=350.0,
        confidence=0.92,
        peak_closed_ear=0.12,
        left_ear=0.12,
        right_ear=0.12,
    )
    assert blink.id is not None
    assert blink.session_id == sess.id

    # Log Gaze Event
    gaze = session_repo.log_gaze_event(
        db=db_session,
        session_id=sess.id,
        norm_x=0.25,
        norm_y=0.45,
        screen_x=320,
        screen_y=324,
        confidence=0.95,
        fixation_state="fixated",
        focused_item_id="need-water",
        dwell_progress=0.85,
    )
    assert gaze.id is not None
    assert gaze.session_id == sess.id

    # End Session
    ended_sess = session_repo.end_session(
        db=db_session,
        session_id=sess.id,
        total_selections=2,
        total_blinks=5,
    )
    assert ended_sess.is_active is False
    assert ended_sess.total_selections == 2


def test_message_and_emergency_repositories(db_session: Session):
    """Verify CommunicationMessage and EmergencyEvent storage and caregiver response lifecycle."""
    caregiver = caregiver_repo.create_caregiver(db=db_session, name="Dr. House")
    patient = patient_repo.create_patient_with_preferences(
        db=db_session,
        patient_code="P-TEST-04",
        name="Test Patient 4",
        caregiver_id=caregiver.id,
    )

    # Log Message
    msg = message_repo.log_message(
        db=db_session,
        patient_id=patient.id,
        raw_text="Water",
        spoken_text="I would like some water to drink, please.",
        category="NEEDS",
    )
    assert msg.id is not None
    assert msg.is_delivered_to_caregiver is True

    # Log Emergency Event
    em = emergency_repo.log_emergency_event(
        db=db_session,
        patient_id=patient.id,
        alert_code="em-test-101",
        emergency_type="EMERGENCY",
        message="EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
        gaze_confidence=0.96,
        blink_confidence=0.94,
    )
    assert em.acknowledged is False

    # Caregiver Acknowledges
    ack = emergency_repo.acknowledge_event(
        db=db_session,
        alert_code="em-test-101",
        caregiver_id=caregiver.id,
    )
    assert ack.acknowledged is True
    assert ack.caregiver_id == caregiver.id


def test_analytics_repository(db_session: Session):
    """Verify daily Analytics aggregation and updates."""
    patient = patient_repo.create_patient_with_preferences(
        db=db_session,
        patient_code="P-TEST-05",
        name="Test Patient 5",
    )

    # Record daily analytics
    rec1 = analytics_repo.record_or_update_daily(
        db=db_session,
        patient_id=patient.id,
        date_str="2026-09-01",
        add_sessions=1,
        add_messages=3,
        add_blinks=10,
        gaze_confidence=0.90,
    )
    assert rec1.total_sessions_count == 1
    assert rec1.total_messages_composed == 3

    # Update same day
    rec2 = analytics_repo.record_or_update_daily(
        db=db_session,
        patient_id=patient.id,
        date_str="2026-09-01",
        add_sessions=1,
        add_messages=2,
        add_blinks=5,
        gaze_confidence=0.92,
    )
    assert rec2.total_sessions_count == 2
    assert rec2.total_messages_composed == 5


def test_cascading_delete_patient(db_session: Session):
    """Verify deleting a patient automatically cleans up child preferences, messages, and sessions."""
    patient = patient_repo.create_patient_with_preferences(
        db=db_session,
        patient_code="P-TEST-DELETE",
        name="Delete Patient",
    )
    p_id = patient.id

    message_repo.log_message(
        db=db_session,
        patient_id=p_id,
        raw_text="Help",
        spoken_text="I need help.",
    )

    # Delete Patient
    patient_repo.delete(db_session, p_id)

    # Check child records deleted
    assert db_session.query(PatientPreference).filter(PatientPreference.patient_id == p_id).first() is None
    assert db_session.query(CommunicationMessage).filter(CommunicationMessage.patient_id == p_id).first() is None
