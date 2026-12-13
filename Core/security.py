"""
COREENGINE SECURITY FOUNDATION

Provides:
- Password hashing and verification
- Secure random token generation
- Data encryption and decryption
- Cryptographic hashing
- File integrity verification
- Secure credential handling
"""

import os
import re
import hmac
import hashlib
import secrets
import logging

from pathlib import Path
from datetime import datetime, timezone

from cryptography.fernet import (
    Fernet,
    InvalidToken
)

from pwdlib import PasswordHash

from core.config import settings


logger = logging.getLogger("COREENGINE.SECURITY")

password_hasher = PasswordHash.recommended()


# ============================================================
# PASSWORD SECURITY
# ============================================================

def hash_password(password: str) -> str:
    """
    Hash a password using the recommended password hashing
    configuration provided by pwdlib.
    """

    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    if len(password) < settings.PASSWORD_MIN_LENGTH:
        raise ValueError(
            f"Password must contain at least "
            f"{settings.PASSWORD_MIN_LENGTH} characters."
        )

    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str
) -> bool:
    """
    Verify a password against its stored hash.
    """

    if not isinstance(password, str):
        return False

    if not isinstance(password_hash, str):
        return False

    try:
        return password_hasher.verify(
            password,
            password_hash
        )

    except Exception:
        logger.warning(
            "Password verification failed."
        )

        return False


def validate_password_strength(password: str) -> dict:
    """
    Evaluate password complexity.
    """

    checks = {
        "minimum_length": (
            len(password) >= settings.PASSWORD_MIN_LENGTH
        ),
        "uppercase": bool(re.search(r"[A-Z]", password)),
        "lowercase": bool(re.search(r"[a-z]", password)),
        "number": bool(re.search(r"[0-9]", password)),
        "special_character": bool(
            re.search(r"[^A-Za-z0-9]", password)
        )
    }

    passed = all(checks.values())

    return {
        "valid": passed,
        "checks": checks,
        "score": sum(checks.values()),
        "maximum_score": len(checks)
    }


# ============================================================
# SECURE RANDOM TOKEN GENERATION
# ============================================================

def generate_secure_token(length: int = 32) -> str:
    """
    Generate a cryptographically secure random token.
    """

    if length < 16:
        raise ValueError(
            "Token length must be at least 16 bytes."
        )

    return secrets.token_urlsafe(length)


def generate_verification_code(length: int = 6) -> str:
    """
    Generate a numeric verification code.
    """

    if length < 4 or length > 12:
        raise ValueError(
            "Verification code length must be 4–12."
        )

    return "".join(
        secrets.choice("0123456789")
        for _ in range(length)
    )
  # ============================================================
# ENCRYPTION KEY MANAGEMENT
# ============================================================

def get_encryption_key() -> bytes:
    """
    Retrieve the configured Fernet encryption key.
    """

    key = settings.ENCRYPTION_KEY

    if not key:
        raise RuntimeError(
            "ENCRYPTION_KEY has not been configured."
        )

    try:
        key_bytes = key.encode("utf-8")

        # Validate that the key is usable.
        Fernet(key_bytes)

        return key_bytes

    except Exception as error:
        raise RuntimeError(
            "The configured encryption key is invalid."
        ) from error


def generate_encryption_key() -> str:
    """
    Generate a new Fernet-compatible encryption key.

    Store this securely in the deployment environment.
    Do not generate a new key every time the application starts.
    """

    return Fernet.generate_key().decode("utf-8")


# ============================================================
# DATA ENCRYPTION
# ============================================================

def encrypt_data(data: str) -> str:
    """
    Encrypt sensitive text data.
    """

    if not isinstance(data, str):
        raise TypeError(
            "Encryption input must be a string."
        )

    if not data:
        return ""

    key = get_encryption_key()

    cipher = Fernet(key)

    encrypted = cipher.encrypt(
        data.encode("utf-8")
    )

    return encrypted.decode("utf-8")


def decrypt_data(encrypted_data: str) -> str:
    """
    Decrypt previously encrypted text data.
    """

    if not isinstance(encrypted_data, str):
        raise TypeError(
            "Encrypted input must be a string."
        )

    if not encrypted_data:
        return ""

    key = get_encryption_key()

    cipher = Fernet(key)

    try:

        decrypted = cipher.decrypt(
            encrypted_data.encode("utf-8")
        )

        return decrypted.decode("utf-8")

    except InvalidToken as error:

        logger.error(
            "Data decryption failed: invalid token."
        )

        raise ValueError(
            "Unable to decrypt the supplied data."
        ) from error


# ============================================================
# BINARY DATA ENCRYPTION
# ============================================================

def encrypt_bytes(data: bytes) -> bytes:
    """
    Encrypt binary information.
    """

    if not isinstance(data, bytes):
        raise TypeError(
            "Input must be bytes."
        )

    cipher = Fernet(
        get_encryption_key()
    )

    return cipher.encrypt(data)


def decrypt_bytes(encrypted_data: bytes) -> bytes:
    """
    Decrypt binary information.
    """

    if not isinstance(encrypted_data, bytes):
        raise TypeError(
            "Input must be bytes."
        )

    cipher = Fernet(
        get_encryption_key()
    )

    try:

        return cipher.decrypt(encrypted_data)

    except InvalidToken as error:

        logger.error(
            "Binary decryption failed."
        )

        raise ValueError(
            "Unable to decrypt binary data."
        ) from error

  # ============================================================
# CRYPTOGRAPHIC HASHING
# ============================================================

def generate_sha256(data: str) -> str:
    """
    Generate a SHA-256 hash of text data.
    """

    if not isinstance(data, str):
        raise TypeError("Input must be a string.")

    return hashlib.sha256(
        data.encode("utf-8")
    ).hexdigest()


def generate_file_hash(file_path: str) -> str:
    """
    Calculate a SHA-256 hash of a file.

    Useful for verifying file integrity.
    """

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError(
            "The requested file does not exist."
        )

    digest = hashlib.sha256()

    with path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            digest.update(chunk)

    return digest.hexdigest()


def verify_file_integrity(
    file_path: str,
    expected_hash: str
) -> bool:
    """
    Compare a file's current hash with its trusted reference hash.
    """

    if not isinstance(expected_hash, str):
        return False

    try:

        actual_hash = generate_file_hash(file_path)

        return hmac.compare_digest(
            actual_hash.lower(),
            expected_hash.lower()
        )

    except (OSError, ValueError):

        return False


# ============================================================
# SECURE VALUE COMPARISON
# ============================================================

def secure_compare(
    first_value: str,
    second_value: str
) -> bool:
    """
    Compare sensitive values without ordinary
    early-exit string comparison.
    """

    if not isinstance(first_value, str):
        return False

    if not isinstance(second_value, str):
        return False

    return hmac.compare_digest(
        first_value.encode("utf-8"),
        second_value.encode("utf-8")
    )


# ============================================================
# CREDENTIAL PROTECTION
# ============================================================

def mask_secret(
    secret: str,
    visible_characters: int = 4
) -> str:
    """
    Mask a credential before displaying it in logs
    or administrative interfaces.
    """

    if not isinstance(secret, str):
        return ""

    if not secret:
        return ""

    if visible_characters < 0:
        visible_characters = 0

    if len(secret) <= visible_characters:
        return "*" * len(secret)

    return (
        "*" * (len(secret) - visible_characters)
        + secret[-visible_characters:]
    )


def sanitize_credentials(
    credentials: dict
) -> dict:
    """
    Return a copy of a credential dictionary
    with sensitive fields masked.
    """

    if not isinstance(credentials, dict):
        raise TypeError(
            "Credentials must be supplied as a dictionary."
        )

    sensitive_terms = (
        "password",
        "secret",
        "token",
        "key",
        "authorization",
        "credential"
    )

    sanitized = {}

    for name, value in credentials.items():

        field_name = str(name).lower()

        if any(
            term in field_name
            for term in sensitive_terms
        ):

            sanitized[name] = (
                mask_secret(str(value))
                if value is not None
                else None
            )

        else:

            sanitized[name] = value

    return sanitized

# ============================================================
# SECURITY EVENT RECORDING
# ============================================================

def record_security_event(
    event_type: str,
    description: str,
    severity: str = "INFO",
    company_id=None,
    actor: str = "SYSTEM"
) -> dict:
    """
    Record a security event in the application log.

    Database-backed security auditing will be connected
    through the dedicated COREGUARD audit subsystem.
    """

    allowed_severities = (
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL"
    )

    if severity not in allowed_severities:
        severity = "WARNING"

    event = {
        "event_type": str(event_type)[:100],
        "description": str(description)[:1000],
        "severity": severity,
        "company_id": company_id,
        "actor": str(actor)[:255],
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }

    log_message = (
        "SECURITY EVENT | "
        f"type={event['event_type']} | "
        f"severity={severity} | "
        f"actor={event['actor']} | "
        f"company_id={company_id}"
    )

    if severity == "CRITICAL":
        logger.critical(log_message)

    elif severity == "ERROR":
        logger.error(log_message)

    elif severity == "WARNING":
        logger.warning(log_message)

    else:
        logger.info(log_message)

    return event


# ============================================================
# SECURITY CONFIGURATION VALIDATION
# ============================================================

def validate_security_configuration() -> dict:
    """
    Check essential security configuration.
    """

    checks = {
        "encryption_enabled": (
            settings.ENCRYPTION_ENABLED
        ),
        "security_monitoring_enabled": (
            settings.SECURITY_MONITORING
        ),
        "audit_logging_enabled": (
            settings.SECURITY_AUDIT_LOGGING
        ),
        "password_minimum_length": (
            settings.PASSWORD_MIN_LENGTH >= 12
        ),
        "login_attempt_limit": (
            settings.MAX_LOGIN_ATTEMPTS >= 1
        ),
        "positive_lockout_duration": (
            settings.ACCOUNT_LOCKOUT_MINUTES > 0
        ),
        "token_expiration_configured": (
            settings.ACCESS_TOKEN_EXPIRE_MINUTES > 0
        )
    }

    problems = [
        name
        for name, passed in checks.items()
        if not passed
    ]

    return {
        "valid": len(problems) == 0,
        "checks": checks,
        "problems": problems,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }


# ============================================================
# SECURITY SYSTEM STATUS
# ============================================================

def security_status() -> dict:
    """
    Return a safe summary of the security subsystem.
    """

    validation = validate_security_configuration()

    return {
        "subsystem": "COREENGINE SECURITY",
        "status": (
            "configured"
            if validation["valid"]
            else "configuration_warning"
        ),
        "password_hashing": "Argon2",
        "encryption": (
            "enabled"
            if settings.ENCRYPTION_ENABLED
            else "disabled"
        ),
        "security_monitoring": (
            settings.SECURITY_MONITORING
        ),
        "audit_logging": (
            settings.SECURITY_AUDIT_LOGGING
        ),
        "configuration_valid": validation["valid"],
        "configuration_problems": validation["problems"],
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
  }
