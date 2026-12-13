"""
COREENGINE CENTRAL CONFIGURATION

Centralized configuration for:
- Application settings
- Database
- Authentication
- Encryption
- Multi-company operations
- COREGUARD security
- Network monitoring
- Automation
- Background workers
- Payment integrations
- Email and notifications
- External APIs
- File storage
- Reporting
- Deployment
"""

import os
import secrets

from pathlib import Path
from functools import lru_cache
from dotenv import load_dotenv


# ============================================================
# DIRECTORY CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
BACKUP_DIR = BASE_DIR / "backups"
REPORT_DIR = BASE_DIR / "reports"
UPLOAD_DIR = BASE_DIR / "uploads"

for directory in [
    DATA_DIR,
    LOG_DIR,
    BACKUP_DIR,
    REPORT_DIR,
    UPLOAD_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)


# ============================================================
# ENVIRONMENT LOADING
# ============================================================

load_dotenv(BASE_DIR / ".env")


def env_string(name, default=""):
    return os.getenv(name, default).strip()


def env_bool(name, default=False):
    value = os.getenv(name)

    if value is None:
        return default

    return value.lower().strip() in (
        "true", "1", "yes", "on"
    )


def env_int(name, default):
    try:
        return int(os.getenv(name, default))
    except (ValueError, TypeError):
        return default


def env_float(name, default):
    try:
        return float(os.getenv(name, default))
    except (ValueError, TypeError):
        return default


def env_list(name, default=None):
    value = os.getenv(name)

    if not value:
        return default or []

    return [
        item.strip()
        for item in value.split(",")
        if item.strip()
    ]


# ============================================================
# APPLICATION SETTINGS
# ============================================================

class Settings:

    def __init__(self):

        self.APP_NAME = env_string(
            "APP_NAME",
            "COREENGINE"
        )

        self.APP_VERSION = "1.0.0"

        self.APP_ENV = env_string(
            "APP_ENV",
            "development"
        )

        self.APP_DEBUG = env_bool(
            "APP_DEBUG",
            False
        )

        self.HOST = env_string(
            "HOST",
            "0.0.0.0"
        )

        self.PORT = env_int(
            "PORT",
            8000
        )

        self.API_PREFIX = env_string(
            "API_PREFIX",
            "/api/v1"
        )

        self.TIMEZONE = env_string(
            "TIMEZONE",
            "UTC"
        )

        self.DEFAULT_CURRENCY = env_string(
            "DEFAULT_CURRENCY",
            "USD"
        )

        self.SUPPORTED_CURRENCIES = env_list(
            "SUPPORTED_CURRENCIES",
            ["USD", "EUR", "GBP", "CAD", "AUD"]
        )

        self.CORS_ORIGINS = env_list(
            "CORS_ORIGINS",
            ["http://localhost:8000"]
        )

        self.ALLOWED_HOSTS = env_list(
            "ALLOWED_HOSTS",
            ["localhost", "127.0.0.1"]
        )

        # ====================================================
        # DATABASE
        # ====================================================

        self.DATABASE_URL = env_string(
            "DATABASE_URL",
            f"sqlite:///{DATA_DIR / 'coreengine.db'}"
        )

        self.DATABASE_POOL_SIZE = env_int(
            "DATABASE_POOL_SIZE",
            10
        )

        self.DATABASE_MAX_OVERFLOW = env_int(
            "DATABASE_MAX_OVERFLOW",
            20
        )

        self.DATABASE_POOL_TIMEOUT = env_int(
            "DATABASE_POOL_TIMEOUT",
            30
        )

        self.DATABASE_ECHO = env_bool(
            "DATABASE_ECHO",
            False
        )

        # ====================================================
        # AUTHENTICATION
        # ====================================================

        self.SECRET_KEY = env_string(
            "SECRET_KEY"
        )

        self.JWT_ALGORITHM = env_string(
            "JWT_ALGORITHM",
            "HS256"
        )

        self.ACCESS_TOKEN_EXPIRE_MINUTES = env_int(
            "ACCESS_TOKEN_EXPIRE_MINUTES",
            30
        )

        self.REFRESH_TOKEN_EXPIRE_DAYS = env_int(
            "REFRESH_TOKEN_EXPIRE_DAYS",
            7
        )

        self.PASSWORD_MIN_LENGTH = env_int(
            "PASSWORD_MIN_LENGTH",
            12
        )

        self.MAX_LOGIN_ATTEMPTS = env_int(
            "MAX_LOGIN_ATTEMPTS",
            5
        )

        self.ACCOUNT_LOCKOUT_MINUTES = env_int(
            "ACCOUNT_LOCKOUT_MINUTES",
            15
        )

        self.REQUIRE_MFA = env_bool(
            "REQUIRE_MFA",
            False
        )

        self.SESSION_TIMEOUT_MINUTES = env_int(
            "SESSION_TIMEOUT_MINUTES",
            30
        )

        # ====================================================
        # ENCRYPTION
        # ====================================================

        self.ENCRYPTION_KEY = env_string(
            "ENCRYPTION_KEY"
        )

        self.ENCRYPTION_ENABLED = env_bool(
            "ENCRYPTION_ENABLED",
            True
        )

        self.ENCRYPTION_ALGORITHM = "FERNET"

        # ====================================================
        # MULTI-COMPANY MANAGEMENT
        # ====================================================

        self.MULTI_TENANT_ENABLED = env_bool(
            "MULTI_TENANT_ENABLED",
            True
        )

        self.COMPANY_REGISTRATION_ENABLED = env_bool(
            "COMPANY_REGISTRATION_ENABLED",
            False
        )

        self.DEFAULT_COMPANY_STATUS = env_string(
            "DEFAULT_COMPANY_STATUS",
            "pending"
        )

        self.COMPANY_DATA_ISOLATION = env_bool(
            "COMPANY_DATA_ISOLATION",
            True
        )

        self.PLATFORM_ADMIN_EMAIL = env_string(
            "PLATFORM_ADMIN_EMAIL"
        )

        # ====================================================
        # COREGUARD SECURITY
        # ====================================================

        self.SECURITY_MONITORING = env_bool(
            "SECURITY_MONITORING",
            True
        )

        self.SECURITY_AUDIT_LOGGING = env_bool(
            "SECURITY_AUDIT_LOGGING",
            True
        )

        self.SECURITY_ALERTS_ENABLED = env_bool(
            "SECURITY_ALERTS_ENABLED",
            True
        )

        self.INTRUSION_DETECTION_ENABLED = env_bool(
            "INTRUSION_DETECTION_ENABLED",
            True
        )

        self.VULNERABILITY_MONITORING = env_bool(
            "VULNERABILITY_MONITORING",
            True
        )

        self.NETWORK_MONITORING = env_bool(
            "NETWORK_MONITORING",
            True
        )

        self.DEVICE_MONITORING = env_bool(
            "DEVICE_MONITORING",
            True
        )

        self.FILE_INTEGRITY_MONITORING = env_bool(
            "FILE_INTEGRITY_MONITORING",
            True
        )

        self.SECURITY_SCAN_INTERVAL = env_int(
            "SECURITY_SCAN_INTERVAL",
            300
        )

        self.SECURITY_ALERT_THRESHOLD = env_string(
            "SECURITY_ALERT_THRESHOLD",
            "medium"
        )

        self.MAX_API_REQUESTS_PER_MINUTE = env_int(
            "MAX_API_REQUESTS_PER_MINUTE",
            120
        )

        # ====================================================
        # AUTOMATION ENGINE
        # ====================================================

        self.AUTOMATION_ENABLED = env_bool(
            "AUTOMATION_ENABLED",
            True
        )

        self.AUTOMATION_MAX_RETRIES = env_int(
            "AUTOMATION_MAX_RETRIES",
            3
        )

        self.AUTOMATION_TIMEOUT_SECONDS = env_int(
            "AUTOMATION_TIMEOUT_SECONDS",
            300
        )

        self.REQUIRE_APPROVAL_FOR_FINANCIAL_ACTIONS = env_bool(
            "REQUIRE_APPROVAL_FOR_FINANCIAL_ACTIONS",
            True
        )

        self.REQUIRE_APPROVAL_FOR_PAYROLL = env_bool(
            "REQUIRE_APPROVAL_FOR_PAYROLL",
            True
        )

        self.REQUIRE_APPROVAL_FOR_REFUNDS = env_bool(
            "REQUIRE_APPROVAL_FOR_REFUNDS",
            True
        )

        # ====================================================
        # BACKGROUND WORKERS
        # ====================================================

        self.REDIS_URL = env_string(
            "REDIS_URL",
            "redis://localhost:6379/0"
        )

        self.CELERY_BROKER_URL = env_string(
            "CELERY_BROKER_URL",
            self.REDIS_URL
        )

        self.CELERY_RESULT_BACKEND = env_string(
            "CELERY_RESULT_BACKEND",
            self.REDIS_URL
        )

        self.WORKER_CONCURRENCY = env_int(
            "WORKER_CONCURRENCY",
            4
        )

        # ====================================================
        # PAYMENT INTEGRATIONS
        # ====================================================

        self.STRIPE_ENABLED = env_bool(
            "STRIPE_ENABLED",
            False
        )

        self.STRIPE_SECRET_KEY = env_string(
            "STRIPE_SECRET_KEY"
        )

        self.STRIPE_WEBHOOK_SECRET = env_string(
            "STRIPE_WEBHOOK_SECRET"
        )

        self.PAYPAL_ENABLED = env_bool(
            "PAYPAL_ENABLED",
            False
        )

        self.PAYPAL_CLIENT_ID = env_string(
            "PAYPAL_CLIENT_ID"
        )

        self.PAYPAL_CLIENT_SECRET = env_string(
            "PAYPAL_CLIENT_SECRET"
        )

        self.PAYPAL_MODE = env_string(
            "PAYPAL_MODE",
            "sandbox"
        )

        # ====================================================
        # EMAIL
        # ====================================================

        self.EMAIL_ENABLED = env_bool(
            "EMAIL_ENABLED",
            False
        )

        self.SMTP_HOST = env_string(
            "SMTP_HOST"
        )

        self.SMTP_PORT = env_int(
            "SMTP_PORT",
            587
        )

        self.SMTP_USERNAME = env_string(
            "SMTP_USERNAME"
        )

        self.SMTP_PASSWORD = env_string(
            "SMTP_PASSWORD"
        )

        self.SMTP_FROM_EMAIL = env_string(
            "SMTP_FROM_EMAIL"
        )

        self.SMTP_USE_TLS = env_bool(
            "SMTP_USE_TLS",
            True
        )

        # ====================================================
        # SMS AND NOTIFICATIONS
        # ====================================================

        self.SMS_ENABLED = env_bool(
            "SMS_ENABLED",
            False
        )

        self.TWILIO_ACCOUNT_SID = env_string(
            "TWILIO_ACCOUNT_SID"
        )

        self.TWILIO_AUTH_TOKEN = env_string(
            "TWILIO_AUTH_TOKEN"
        )

        self.TWILIO_PHONE_NUMBER = env_string(
            "TWILIO_PHONE_NUMBER"
        )

        self.NOTIFICATION_ENABLED = env_bool(
            "NOTIFICATION_ENABLED",
            True
        )

        # ====================================================
        # EXTERNAL API INTEGRATIONS
        # ====================================================

        self.EXTERNAL_APIS_ENABLED = env_bool(
            "EXTERNAL_APIS_ENABLED",
            True
        )

        self.API_TIMEOUT_SECONDS = env_int(
            "API_TIMEOUT_SECONDS",
            30
        )

        self.API_MAX_RETRIES = env_int(
            "API_MAX_RETRIES",
            3
        )

        self.WEBHOOK_SECRET = env_string(
            "WEBHOOK_SECRET"
        )

        # ====================================================
        # FILE STORAGE
        # ====================================================

        self.STORAGE_TYPE = env_string(
            "STORAGE_TYPE",
            "local"
        )

        self.MAX_UPLOAD_SIZE_MB = env_int(
            "MAX_UPLOAD_SIZE_MB",
            25
        )

        self.ALLOWED_UPLOAD_EXTENSIONS = env_list(
            "ALLOWED_UPLOAD_EXTENSIONS",
            [
                ".pdf",
                ".csv",
                ".xlsx",
                ".png",
                ".jpg",
                ".jpeg",
                ".txt"
            ]
        )

        # ====================================================
        # BACKUPS AND RECOVERY
        # ====================================================

        self.BACKUP_ENABLED = env_bool(
            "BACKUP_ENABLED",
            True
        )

        self.BACKUP_INTERVAL_HOURS = env_int(
            "BACKUP_INTERVAL_HOURS",
            24
        )

        self.BACKUP_RETENTION_DAYS = env_int(
            "BACKUP_RETENTION_DAYS",
            30
        )

        self.BACKUP_ENCRYPTION_ENABLED = env_bool(
            "BACKUP_ENCRYPTION_ENABLED",
            True
        )

        # ====================================================
        # REPORTING
        # ====================================================

        self.REPORTING_ENABLED = env_bool(
            "REPORTING_ENABLED",
            True
        )

        self.REPORT_FORMATS = env_list(
            "REPORT_FORMATS",
            ["pdf", "csv", "xlsx"]
        )

        # ====================================================
        # MONITORING
        # ====================================================

        self.SYSTEM_METRICS_ENABLED = env_bool(
            "SYSTEM_METRICS_ENABLED",
            True
        )

        self.PERFORMANCE_MONITORING = env_bool(
            "PERFORMANCE_MONITORING",
            True
        )

        self.LOG_LEVEL = env_string(
            "LOG_LEVEL",
            "INFO"
        )

        self.LOG_RETENTION_DAYS = env_int(
            "LOG_RETENTION_DAYS",
            30
        )

    # ========================================================
    # ENVIRONMENT PROPERTIES
    # ========================================================

    @property
    def is_production(self):
        return self.APP_ENV.lower() == "production"

    @property
    def is_development(self):
        return self.APP_ENV.lower() == "development"

    @property
    def database_is_sqlite(self):
        return self.DATABASE_URL.startswith("sqlite")

    # ========================================================
    # CONFIGURATION VALIDATION
    # ========================================================

    def validate(self):

        errors = []

        if not self.APP_NAME:
            errors.append("APP_NAME cannot be empty.")

        if self.PORT < 1 or self.PORT > 65535:
            errors.append("PORT must be between 1 and 65535.")

        if self.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
            errors.append("Token expiration must be positive.")

        if self.PASSWORD_MIN_LENGTH < 12:
            errors.append("Password minimum length must be at least 12.")

        if self.MAX_LOGIN_ATTEMPTS < 1:
            errors.append("MAX_LOGIN_ATTEMPTS must be positive.")

        if self.ACCOUNT_LOCKOUT_MINUTES < 1:
            errors.append("ACCOUNT_LOCKOUT_MINUTES must be positive.")

        if self.DATABASE_POOL_SIZE < 1:
            errors.append("DATABASE_POOL_SIZE must be positive.")

        if self.MAX_UPLOAD_SIZE_MB < 1:
            errors.append("MAX_UPLOAD_SIZE_MB must be positive.")

        if self.SECURITY_SCAN_INTERVAL < 1:
            errors.append("SECURITY_SCAN_INTERVAL must be positive.")

        if self.is_production:

            if self.APP_DEBUG:
                errors.append(
                    "Debug mode cannot be enabled in production."
                )

            if not self.SECRET_KEY:
                errors.append(
                    "Production requires SECRET_KEY."
                )

            if not self.ENCRYPTION_KEY:
                errors.append(
                    "Production requires ENCRYPTION_KEY."
                )

            if self.database_is_sqlite:
                errors.append(
                    "Production should use PostgreSQL, not SQLite."
                )

            if "*" in self.CORS_ORIGINS:
                errors.append(
                    "Wildcard CORS origins are not allowed in production."
                )

            if not self.ALLOWED_HOSTS:
                errors.append(
                    "Production requires explicit allowed hosts."
                )

        if errors:
            raise ValueError(
                "COREENGINE configuration errors: "
                + " | ".join(errors)
            )

        return True

    # ========================================================
    # SAFE CONFIGURATION SUMMARY
    # ========================================================

    def public_configuration(self):

        return {
            "application": self.APP_NAME,
            "version": self.APP_VERSION,
            "environment": self.APP_ENV,
            "debug": self.APP_DEBUG,
            "database_type": (
                "SQLite"
                if self.database_is_sqlite
                else "External database"
            ),
            "multi_tenant": self.MULTI_TENANT_ENABLED,
            "security_monitoring": self.SECURITY_MONITORING,
            "automation": self.AUTOMATION_ENABLED,
            "reporting": self.REPORTING_ENABLED,
            "email_enabled": self.EMAIL_ENABLED,
            "sms_enabled": self.SMS_ENABLED,
            "backup_enabled": self.BACKUP_ENABLED
        }


# ============================================================
# GLOBAL SETTINGS INSTANCE
# ============================================================

@lru_cache(maxsize=1)
def get_settings():

    return Settings()


settings = get_settings()


# ============================================================
# SECRET GENERATION HELPERS
# ============================================================

def generate_application_secret(length=64):

    return secrets.token_urlsafe(length)


def generate_webhook_secret(length=48):

    return secrets.token_urlsafe(length)


# ============================================================
# CONFIGURATION VALIDATION ENTRY POINT
# ============================================================

def validate_configuration():

    return settings.validate()
