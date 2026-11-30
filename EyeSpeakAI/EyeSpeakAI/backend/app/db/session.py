"""Database Engine, Session Factory, and SQLite PRAGMA Configuration."""

import logging
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.db.base import Base

logger = logging.getLogger("eyespeak.db")

# SQLite connection args for multi-threaded FastAPI access
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,
    future=True,
)


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Enable foreign key constraints and Write-Ahead Logging (WAL) for SQLite."""
    if settings.DATABASE_URL.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    future=True,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a thread-scoped database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _migrate_sqlite_columns() -> None:
    """Ensure missing columns in existing SQLite tables are added gracefully and nullable constraints are aligned."""
    if not settings.DATABASE_URL.startswith("sqlite"):
        return
    try:
        with engine.connect() as conn:
            # 1. Check users table
            user_info = conn.exec_driver_sql("PRAGMA table_info(users)").fetchall()
            existing_cols = {row[1]: row for row in user_info}
            if existing_cols:
                email_info = existing_cols.get("email")
                # If email has notnull == 1, rebuild table to allow nullable email
                if email_info and email_info[3] == 1:
                    conn.exec_driver_sql("PRAGMA foreign_keys=OFF")
                    conn.exec_driver_sql("""
                        CREATE TABLE users_new (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            name VARCHAR(120) NOT NULL,
                            username VARCHAR(100),
                            email VARCHAR(255),
                            phone VARCHAR(50),
                            hashed_password VARCHAR(255) NOT NULL,
                            role VARCHAR(50) NOT NULL DEFAULT 'PATIENT',
                            identifier_code VARCHAR(50),
                            is_verified BOOLEAN DEFAULT 0 NOT NULL,
                            verification_token VARCHAR(255),
                            verification_token_expires_at DATETIME,
                            reset_token VARCHAR(255),
                            reset_token_expires_at DATETIME,
                            last_verification_sent_at DATETIME,
                            created_at DATETIME,
                            updated_at DATETIME
                        )
                    """)
                    conn.exec_driver_sql("""
                        INSERT INTO users_new (id, name, username, email, phone, hashed_password, role, identifier_code, is_verified, verification_token, verification_token_expires_at, reset_token, reset_token_expires_at, last_verification_sent_at, created_at, updated_at)
                        SELECT id, name, 
                               CASE WHEN 'username' IN (SELECT name FROM pragma_table_info('users')) THEN username ELSE NULL END,
                               email, 
                               CASE WHEN 'phone' IN (SELECT name FROM pragma_table_info('users')) THEN phone ELSE NULL END,
                               hashed_password, role, identifier_code, is_verified, verification_token, verification_token_expires_at, reset_token, reset_token_expires_at, last_verification_sent_at, created_at, updated_at FROM users
                    """)
                    conn.exec_driver_sql("DROP TABLE users")
                    conn.exec_driver_sql("ALTER TABLE users_new RENAME TO users")
                    conn.exec_driver_sql("PRAGMA foreign_keys=ON")
                    logger.info("Rebuilt 'users' table with nullable email and full schema")
                else:
                    cols_to_add = [
                        ("firebase_uid", "VARCHAR(128)"),
                        ("username", "VARCHAR(100)"),
                        ("phone", "VARCHAR(50)"),
                        ("is_verified", "BOOLEAN DEFAULT 0"),
                        ("email_verified", "BOOLEAN DEFAULT 0"),
                        ("phone_verified", "BOOLEAN DEFAULT 0"),
                        ("verification_method", "VARCHAR(20)"),
                        ("verification_token", "VARCHAR(255)"),
                        ("verification_token_expires_at", "DATETIME"),
                        ("reset_token", "VARCHAR(255)"),
                        ("reset_token_expires_at", "DATETIME"),
                        ("last_verification_sent_at", "DATETIME"),
                    ]
                    for col_name, col_type in cols_to_add:
                        if col_name not in existing_cols:
                            conn.exec_driver_sql(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
                            logger.info("Migrated users table: added column [%s]", col_name)

                # Ensure global unique index on LOWER(email) across all roles
                dup_emails = conn.exec_driver_sql(
                    "SELECT LOWER(email), COUNT(*) FROM users WHERE email IS NOT NULL AND email != '' GROUP BY LOWER(email) HAVING COUNT(*) > 1"
                ).fetchall()
                if dup_emails:
                    logger.warning("Duplicate emails found in users table (preserving data): %s", dup_emails)
                else:
                    conn.exec_driver_sql(
                        "CREATE UNIQUE INDEX IF NOT EXISTS uq_users_lower_email ON users(LOWER(email)) WHERE email IS NOT NULL AND email != ''"
                    )

            # 2. Check email_otps table
            otp_info = conn.exec_driver_sql("PRAGMA table_info(email_otps)").fetchall()
            otp_cols = {row[1]: row for row in otp_info}
            if otp_cols:
                otp_email_info = otp_cols.get("email")
                if otp_email_info and otp_email_info[3] == 1:
                    conn.exec_driver_sql("PRAGMA foreign_keys=OFF")
                    conn.exec_driver_sql("""
                        CREATE TABLE email_otps_new (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            identifier VARCHAR(255),
                            email VARCHAR(255),
                            phone VARCHAR(50),
                            channel VARCHAR(20) NOT NULL DEFAULT 'EMAIL',
                            otp_code VARCHAR(6) NOT NULL,
                            purpose VARCHAR(30) NOT NULL,
                            payload TEXT,
                            attempts INTEGER NOT NULL DEFAULT 0,
                            expires_at DATETIME NOT NULL,
                            last_sent_at DATETIME NOT NULL,
                            is_consumed BOOLEAN NOT NULL DEFAULT 0,
                            reset_token VARCHAR(255),
                            created_at DATETIME,
                            updated_at DATETIME
                        )
                    """)
                    conn.exec_driver_sql("""
                        INSERT INTO email_otps_new (id, identifier, email, phone, channel, otp_code, purpose, payload, attempts, expires_at, last_sent_at, is_consumed, reset_token, created_at, updated_at)
                        SELECT id, 
                               CASE WHEN 'identifier' IN (SELECT name FROM pragma_table_info('email_otps')) THEN identifier ELSE email END,
                               email, 
                               CASE WHEN 'phone' IN (SELECT name FROM pragma_table_info('email_otps')) THEN phone ELSE NULL END,
                               CASE WHEN 'channel' IN (SELECT name FROM pragma_table_info('email_otps')) THEN channel ELSE 'EMAIL' END,
                               otp_code, purpose, payload, attempts, expires_at, last_sent_at, is_consumed, reset_token, created_at, updated_at FROM email_otps
                    """)
                    conn.exec_driver_sql("DROP TABLE email_otps")
                    conn.exec_driver_sql("ALTER TABLE email_otps_new RENAME TO email_otps")
                    conn.exec_driver_sql("PRAGMA foreign_keys=ON")
                    logger.info("Rebuilt 'email_otps' table with nullable email and multi-channel schema")
                else:
                    otp_cols_to_add = [
                        ("identifier", "VARCHAR(255)"),
                        ("phone", "VARCHAR(50)"),
                        ("channel", "VARCHAR(20) DEFAULT 'EMAIL'"),
                    ]
                    for col_name, col_type in otp_cols_to_add:
                        if col_name not in otp_cols:
                            conn.exec_driver_sql(f"ALTER TABLE email_otps ADD COLUMN {col_name} {col_type}")
                            logger.info("Migrated email_otps table: added column [%s]", col_name)

            conn.commit()
    except Exception as e:
        logger.warning("SQLite column migration warning: %s", e)


def init_db() -> None:
    """Create all database tables registered with Base.metadata and apply lightweight migrations."""
    # Import all models to ensure they are registered with Base.metadata
    import app.models  # noqa: F401

    logger.info("Initializing database tables for [%s]...", settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    _migrate_sqlite_columns()
    logger.info("Database tables verified/created successfully.")
