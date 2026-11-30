"""Database Seeder initializing default patient, caregiver, preference, and demo user records."""

import logging
from sqlalchemy.orm import Session

from app.db.repositories import caregiver_repo, patient_repo, user_repo
from app.db.session import SessionLocal, init_db

logger = logging.getLogger("eyespeak.db.init")


def upgrade_sqlite_schema(db: Session) -> None:
    """Safely apply missing column upgrades to existing SQLite tables."""
    try:
        connection = db.connection()
        # 1. Upgrade users table
        user_cols = [c[1] for c in connection.exec_driver_sql("PRAGMA table_info(users)").fetchall()]
        if "username" not in user_cols:
            connection.exec_driver_sql("ALTER TABLE users ADD COLUMN username VARCHAR(100)")
            logger.info("Upgraded 'users' table: added 'username' column")
        if "phone" not in user_cols:
            connection.exec_driver_sql("ALTER TABLE users ADD COLUMN phone VARCHAR(50)")
            logger.info("Upgraded 'users' table: added 'phone' column")

        # 1b. Ensure case-insensitive unique index on users.email across all roles
        dup_rows = connection.exec_driver_sql(
            "SELECT LOWER(email), COUNT(*) FROM users WHERE email IS NOT NULL AND email != '' GROUP BY LOWER(email) HAVING COUNT(*) > 1"
        ).fetchall()
        if dup_rows:
            logger.warning("Duplicate emails detected in users table (preserving existing records): %s", dup_rows)
        else:
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_users_lower_email ON users(LOWER(email)) WHERE email IS NOT NULL AND email != ''"
            )
            logger.info("Unique index on LOWER(email) verified on 'users' table")

        # 2. Upgrade email_otps table
        otp_cols = [c[1] for c in connection.exec_driver_sql("PRAGMA table_info(email_otps)").fetchall()]
        if "identifier" not in otp_cols:
            connection.exec_driver_sql("ALTER TABLE email_otps ADD COLUMN identifier VARCHAR(255)")
            logger.info("Upgraded 'email_otps' table: added 'identifier' column")
        if "phone" not in otp_cols:
            connection.exec_driver_sql("ALTER TABLE email_otps ADD COLUMN phone VARCHAR(50)")
            logger.info("Upgraded 'email_otps' table: added 'phone' column")
        if "channel" not in otp_cols:
            connection.exec_driver_sql("ALTER TABLE email_otps ADD COLUMN channel VARCHAR(20) DEFAULT 'EMAIL'")
            logger.info("Upgraded 'email_otps' table: added 'channel' column")

        # 3. Upgrade patients table
        patient_cols = [c[1] for c in connection.exec_driver_sql("PRAGMA table_info(patients)").fetchall()]
        if "email" not in patient_cols:
            connection.exec_driver_sql("ALTER TABLE patients ADD COLUMN email VARCHAR(255)")
            logger.info("Upgraded 'patients' table: added 'email' column")
        if "age" not in patient_cols:
            connection.exec_driver_sql("ALTER TABLE patients ADD COLUMN age INTEGER")
            logger.info("Upgraded 'patients' table: added 'age' column")
        if "gender" not in patient_cols:
            connection.exec_driver_sql("ALTER TABLE patients ADD COLUMN gender VARCHAR(20)")
            logger.info("Upgraded 'patients' table: added 'gender' column")

        # 4. Upgrade communication_messages table
        msg_cols = [c[1] for c in connection.exec_driver_sql("PRAGMA table_info(communication_messages)").fetchall()]
        if "patient_name" not in msg_cols:
            connection.exec_driver_sql("ALTER TABLE communication_messages ADD COLUMN patient_name VARCHAR(100)")
            logger.info("Upgraded 'communication_messages' table: added 'patient_name' column")
        if "patient_email" not in msg_cols:
            connection.exec_driver_sql("ALTER TABLE communication_messages ADD COLUMN patient_email VARCHAR(255)")
            logger.info("Upgraded 'communication_messages' table: added 'patient_email' column")
        if "patient_code" not in msg_cols:
            connection.exec_driver_sql("ALTER TABLE communication_messages ADD COLUMN patient_code VARCHAR(50)")
            logger.info("Upgraded 'communication_messages' table: added 'patient_code' column")
        db.commit()
    except Exception as exc:
        logger.warning("SQLite schema check/upgrade notice: %s", exc)


def seed_database_defaults(db: Session) -> None:
    """Seed initial demo patient, caregiver, preference, and demo user records if database is empty."""
    upgrade_sqlite_schema(db)

    # 1. Ensure at least one default caregiver exists
    caregiver = caregiver_repo.get(db, 1)
    if not caregiver:
        caregiver = caregiver_repo.create_caregiver(
            db=db,
            name="Dr. Sarah Connor",
            role="Attending Physician / Caregiver",
            contact_number="+1-555-0199",
            email="caregiver@hospital.local",
        )
        logger.info("Seeded default caregiver: [%s] (ID: %d)", caregiver.name, caregiver.id)

    # 2. Ensure default patient #101 exists
    patient = patient_repo.get_by_code(db, "P-101")
    if not patient:
        patient = patient_repo.create_patient_with_preferences(
            db=db,
            patient_code="P-101",
            name="Alex Morgan",
            email="patient@eyespeak.local",
            room_number="Room 402",
            notes="Locked-in assistive gaze calibration profile active.",
            caregiver_id=caregiver.id,
            pref_kwargs={
                "dwell_time_ms": 1200,
                "blink_min_duration_ms": 220,
                "blink_max_duration_ms": 850,
                "ear_threshold": 0.21,
                "high_contrast_theme": True,
                "tts_voice_rate": 165,
                "tts_volume": 0.95,
                "preferred_category": "NEEDS",
            },
        )
        logger.info("Seeded default patient: [%s] (Code: %s)", patient.name, patient.patient_code)
    else:
        # Keep name and email updated if previously default
        if patient.name in ("Patient #101", "Patient"):
            patient.name = "Alex Morgan"
        if not patient.email:
            patient.email = "patient@eyespeak.local"
        db.commit()

    # 3. Seed Default Demo Users for the 3 Roles
    demo_users = [
        {
            "name": "Alex Morgan",
            "username": "patient",
            "email": "patient@eyespeak.local",
            "phone": "+15550190101",
            "password": "Patient@123",
            "role": "PATIENT",
            "identifier_code": "P-101",
        },
        {
            "name": "Nurse Rachel Adams",
            "username": "caregiver",
            "email": "caregiver@eyespeak.local",
            "phone": "+15550190204",
            "password": "Caregiver@123",
            "role": "CAREGIVER",
            "identifier_code": "CG-204",
        },
        {
            "name": "Dr. Ethan Hayes",
            "username": "doctor",
            "email": "doctor@eyespeak.local",
            "phone": "+15550190501",
            "password": "Doctor@123",
            "role": "DOCTOR",
            "identifier_code": "DOC-501",
        },
    ]

    for u in demo_users:
        existing = user_repo.get_by_email(db, u["email"])
        if not existing:
            existing = user_repo.get_by_username(db, u["username"])
        if not existing:
            user_repo.create_user(
                db=db,
                name=u["name"],
                username=u["username"],
                email=u["email"],
                phone=u["phone"],
                password=u["password"],
                role=u["role"],
                identifier_code=u["identifier_code"],
                is_verified=True,
            )
            logger.info("Seeded demo user account: [%s] (%s, %s)", u["name"], u["email"], u["role"])
        else:
            if not existing.is_verified:
                existing.is_verified = True
            if not existing.username:
                existing.username = u["username"]
            if not existing.phone:
                existing.phone = u["phone"]
            db.commit()


def setup_database() -> None:
    """Full database startup routine creating tables and seeding initial data."""
    init_db()
    with SessionLocal() as db:
        seed_database_defaults(db)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    setup_database()
