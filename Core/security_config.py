
from dataclasses import dataclass


@dataclass(frozen=True)
class SecurityConfig:

    password_min_length: int = 12

    max_login_attempts: int = 5

    lockout_minutes: int = 15

    require_mfa: bool = True

    audit_logging: bool = True

    encrypt_sensitive_data: bool = True

    monitor_login_activity: bool = True

    monitor_api_activity: bool = True

    detect_suspicious_activity: bool = True

    session_timeout_minutes: int = 30

    max_api_requests_per_minute: int = 120


security_config = SecurityConfig()
