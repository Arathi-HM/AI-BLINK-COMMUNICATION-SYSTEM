import os
from pathlib import Path
from typing import Dict, List, Optional
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Explicitly search and load .env from project root, backend dir, and frontend dir
_base_dir = Path(__file__).resolve().parent.parent.parent
_env_locations = [
    _base_dir.parent / ".env",  # Root: EyeSpeakAI/.env
    _base_dir / ".env",         # Backend root: backend/.env
    Path.cwd() / ".env",        # Current working dir .env
    Path.cwd() / "frontend" / ".env",
]

for _env_path in _env_locations:
    if _env_path.exists():
        load_dotenv(dotenv_path=_env_path, override=False)


def _resolve_env_var(keys: List[str], default: str = "") -> str:
    """Resolve environment variable across multiple naming conventions (FIREBASE_*, VITE_FIREBASE_*, REACT_APP_FIREBASE_*)."""
    for k in keys:
        val = os.getenv(k, "").strip()
        if val:
            return val
    return default


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "EyeSpeakAI"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # Network & Server
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    ALLOWED_CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"

    # Database
    DATABASE_URL: str = "sqlite:///./eyespeak.db"

    # SMTP Email Configuration (Google Gmail SMTP & Standard Relays)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_SECURE: bool = False
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_NAME: str = "EyeSpeak AI"
    SMTP_FROM_EMAIL: str = ""
    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    OTP_EXPIRE_MINUTES: int = 5
    OTP_LENGTH: int = 6

    # Firebase Authentication Client Configuration (Client-safe public config)
    FIREBASE_API_KEY: str = ""
    FIREBASE_AUTH_DOMAIN: str = ""
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_STORAGE_BUCKET: str = ""
    FIREBASE_MESSAGING_SENDER_ID: str = ""
    FIREBASE_APP_ID: str = ""
    FIREBASE_MEASUREMENT_ID: str = ""

    # Application Secret Key
    SECRET_KEY: str = "eyespeak_ai_secure_clinical_secret_key_2026"

    # Vision & Gaze Defaults
    DEFAULT_CAMERA_INDEX: int = 0
    DEFAULT_DWELL_TIME_MS: int = 1200
    DEFAULT_BLINK_THRESHOLD_MS: int = 350
    DEFAULT_CONFIDENCE_THRESHOLD: float = 0.65

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def effective_smtp_user(self) -> str:
        val = self.SMTP_USERNAME.strip() or _resolve_env_var(["SMTP_USERNAME", "GMAIL_ADDRESS", "EMAIL_USER"])
        return val

    @property
    def effective_smtp_password(self) -> str:
        val = self.SMTP_PASSWORD.strip() or _resolve_env_var(["SMTP_PASSWORD", "GMAIL_APP_PASSWORD", "EMAIL_PASS"])
        return val

    @property
    def effective_from_email(self) -> str:
        return self.SMTP_FROM_EMAIL.strip() or self.effective_smtp_user or "noreply@eyespeak.ai"

    @property
    def effective_from_name(self) -> str:
        return self.SMTP_FROM_NAME.strip() or "EyeSpeak AI"

    @property
    def effective_smtp_tls(self) -> bool:
        if self.SMTP_PORT == 465 or self.SMTP_SSL:
            return False
        return self.SMTP_TLS or (not self.SMTP_SECURE)

    @property
    def is_smtp_configured(self) -> bool:
        """Check if minimum required SMTP credentials are provided and not placeholders."""
        u = self.effective_smtp_user
        p = self.effective_smtp_password
        if not u or not p:
            return False
        if "YOUR_" in u.upper() or "YOUR_" in p.upper() or "replace" in u.lower() or "replace" in p.lower() or "dummy" in p.lower():
            return False
        return True

    @property
    def smtp_diagnostics(self) -> Dict[str, str]:
        """Safe YES/NO diagnostics for SMTP configuration without leaking passwords or secrets."""
        u = self.effective_smtp_user
        p = self.effective_smtp_password
        u_status = "NO"
        if u:
            u_status = "PLACEHOLDER (YOUR_GMAIL_ADDRESS)" if "YOUR_" in u.upper() else f"YES ({u.split('@')[0][:3]}***@{u.split('@')[-1] if '@' in u else ''})"
        p_status = "NO"
        if p:
            p_status = "PLACEHOLDER (YOUR_16_CHARACTER_GMAIL_APP_PASSWORD)" if "YOUR_" in p.upper() or "REPLACE" in p.upper() else "YES (Configured)"
            
        return {
            "SMTP_HOST": f"YES ({self.SMTP_HOST}:{self.SMTP_PORT})",
            "SMTP_USERNAME": u_status,
            "SMTP_PASSWORD": p_status,
            "SMTP_FROM_NAME": self.effective_from_name,
            "OTP_EXPIRE_MINUTES": f"{self.OTP_EXPIRE_MINUTES} min",
            "STATUS": "READY (Gmail SMTP active)" if self.is_smtp_configured else "INCOMPLETE (Add credentials in .env)",
        }

    @property
    def resolved_api_key(self) -> str:
        return self.FIREBASE_API_KEY.strip() or _resolve_env_var(["FIREBASE_API_KEY", "VITE_FIREBASE_API_KEY", "REACT_APP_FIREBASE_API_KEY", "FIREBASE_WEB_API_KEY"])

    @property
    def resolved_auth_domain(self) -> str:
        return self.FIREBASE_AUTH_DOMAIN.strip() or _resolve_env_var(["FIREBASE_AUTH_DOMAIN", "VITE_FIREBASE_AUTH_DOMAIN", "REACT_APP_FIREBASE_AUTH_DOMAIN"])

    @property
    def resolved_project_id(self) -> str:
        return self.FIREBASE_PROJECT_ID.strip() or _resolve_env_var(["FIREBASE_PROJECT_ID", "VITE_FIREBASE_PROJECT_ID", "REACT_APP_FIREBASE_PROJECT_ID"])

    @property
    def resolved_storage_bucket(self) -> str:
        return self.FIREBASE_STORAGE_BUCKET.strip() or _resolve_env_var(["FIREBASE_STORAGE_BUCKET", "VITE_FIREBASE_STORAGE_BUCKET", "REACT_APP_FIREBASE_STORAGE_BUCKET"])

    @property
    def resolved_messaging_sender_id(self) -> str:
        return self.FIREBASE_MESSAGING_SENDER_ID.strip() or _resolve_env_var(["FIREBASE_MESSAGING_SENDER_ID", "VITE_FIREBASE_MESSAGING_SENDER_ID", "REACT_APP_FIREBASE_MESSAGING_SENDER_ID"])

    @property
    def resolved_app_id(self) -> str:
        return self.FIREBASE_APP_ID.strip() or _resolve_env_var(["FIREBASE_APP_ID", "VITE_FIREBASE_APP_ID", "REACT_APP_FIREBASE_APP_ID"])

    @property
    def resolved_measurement_id(self) -> str:
        return self.FIREBASE_MEASUREMENT_ID.strip() or _resolve_env_var(["FIREBASE_MEASUREMENT_ID", "VITE_FIREBASE_MEASUREMENT_ID", "REACT_APP_FIREBASE_MEASUREMENT_ID"])

    @property
    def is_firebase_configured(self) -> bool:
        """Check if minimum required Firebase Web credentials are provided and not placeholders."""
        key = self.resolved_api_key
        domain = self.resolved_auth_domain
        project = self.resolved_project_id
        is_dummy = "replace" in key.lower() or "dummy" in key.lower() or key == ""
        return bool(key and domain and project and not is_dummy)

    @property
    def firebase_web_config(self) -> Dict[str, str]:
        """Client-safe Firebase Web Configuration object for frontend initialization."""
        return {
            "apiKey": self.resolved_api_key,
            "authDomain": self.resolved_auth_domain,
            "projectId": self.resolved_project_id,
            "storageBucket": self.resolved_storage_bucket,
            "messagingSenderId": self.resolved_messaging_sender_id,
            "appId": self.resolved_app_id,
            "measurementId": self.resolved_measurement_id,
        }

    @property
    def firebase_diagnostics(self) -> Dict[str, str]:
        """Safe diagnostics for Firebase Web configuration without leaking secrets."""
        key = self.resolved_api_key
        domain = self.resolved_auth_domain
        project = self.resolved_project_id
        app_id = self.resolved_app_id
        return {
            "FIREBASE_API_KEY": f"YES ({key[:8]}...)" if key and "dummy" not in key.lower() else ("PLACEHOLDER" if "dummy" in key.lower() else "NO"),
            "FIREBASE_AUTH_DOMAIN": f"YES ({domain})" if domain else "NO",
            "FIREBASE_PROJECT_ID": f"YES ({project})" if project else "NO",
            "FIREBASE_APP_ID": f"YES ({app_id[:10]}...)" if app_id else "NO",
            "STATUS": "CONFIGURED" if self.is_firebase_configured else "MISSING_OR_UNCONFIGURED",
        }


settings = Settings()
