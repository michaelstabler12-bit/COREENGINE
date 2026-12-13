
from core.config import settings, validate_configuration


def validate_system():

    errors = []

    if not settings.APP_NAME:
        errors.append("Application name missing")

    if settings.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
        errors.append("Invalid token expiration")

    if settings.MAX_LOGIN_ATTEMPTS < 1:
        errors.append("Invalid login attempt limit")

    if settings.is_production:

        if not settings.SECRET_KEY:
            errors.append("Production secret key missing")

        if not settings.ENCRYPTION_KEY:
            errors.append("Production encryption key missing")

        if settings.APP_DEBUG:
            errors.append("Production debug mode enabled")

    if errors:

        return {
            "valid": False,
            "errors": errors
        }

    validate_configuration()

    return {
        "valid": True,
        "errors": []
    }


if __name__ == "__main__":

    result = validate_system()

    print(result)
