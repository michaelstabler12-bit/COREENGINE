"""
COREENGINE DATABASE CONNECTION MANAGER

Features:
- SQLAlchemy database engine
- SQLite development support
- PostgreSQL production support
- Database session management
- Connection pooling
- SQLite performance configuration
- Database initialization
- Connection health checks
"""

import os
import logging

from pathlib import Path
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import (
    create_engine,
    event,
    text,
)

from sqlalchemy.engine import Engine
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    Session,
)


logger = logging.getLogger("COREENGINE.DATABASE")


# ============================================================
# DATABASE DIRECTORIES
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./data/coreengine.db"
).strip()


DATABASE_ECHO = (
    os.getenv("DATABASE_ECHO", "false").lower()
    in ("1", "true", "yes")
)


DATABASE_POOL_SIZE = int(
    os.getenv("DATABASE_POOL_SIZE", "10")
)


DATABASE_MAX_OVERFLOW = int(
    os.getenv("DATABASE_MAX_OVERFLOW", "20")
)


DATABASE_POOL_TIMEOUT = int(
    os.getenv("DATABASE_POOL_TIMEOUT", "30")
)


DATABASE_POOL_RECYCLE = int(
    os.getenv("DATABASE_POOL_RECYCLE", "1800")
)


IS_SQLITE = DATABASE_URL.startswith("sqlite")


IS_POSTGRESQL = DATABASE_URL.startswith(
    ("postgresql://", "postgresql+psycopg://")
)


# ============================================================
# PRODUCTION DATABASE VALIDATION
# ============================================================

APP_ENV = os.getenv(
    "APP_ENV",
    "development"
).lower()


if APP_ENV == "production" and IS_SQLITE:

    raise RuntimeError(
        "SQLite is not permitted in production. "
        "Configure DATABASE_URL to use PostgreSQL."
    )


if not IS_SQLITE and not IS_POSTGRESQL:

    raise RuntimeError(
        "Unsupported database URL. "
        "Use SQLite or PostgreSQL."
    )


# ============================================================
# SQLALCHEMY BASE MODEL
# ============================================================

Base = declarative_base()


# ============================================================
# ENGINE OPTIONS
# ============================================================

ENGINE_OPTIONS = {
    "echo": DATABASE_ECHO,
    "pool_pre_ping": True,
}


if IS_SQLITE:

    ENGINE_OPTIONS["connect_args"] = {
        "check_same_thread": False,
        "timeout": 30,
    }

else:

    ENGINE_OPTIONS.update({

        "pool_size": DATABASE_POOL_SIZE,

        "max_overflow": DATABASE_MAX_OVERFLOW,

        "pool_timeout": DATABASE_POOL_TIMEOUT,

        "pool_recycle": DATABASE_POOL_RECYCLE,

    })


# ============================================================
# DATABASE ENGINE
# ============================================================

engine: Engine = create_engine(
    DATABASE_URL,
    **ENGINE_OPTIONS
)


# ============================================================
# SESSION FACTORY
# ============================================================

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# ============================================================
# SQLITE CONNECTION OPTIMIZATION
# ============================================================

if IS_SQLITE:

    @event.listens_for(engine, "connect")
    def configure_sqlite_connection(
        dbapi_connection,
        connection_record
    ):

        cursor = dbapi_connection.cursor()

        cursor.execute("PRAGMA foreign_keys=ON")

        cursor.execute("PRAGMA journal_mode=WAL")

        cursor.execute("PRAGMA synchronous=NORMAL")

        cursor.execute("PRAGMA busy_timeout=30000")

        cursor.close()


# ============================================================
# DATABASE ENGINE ACCESS
# ============================================================

def get_database_engine() -> Engine:

    """
    Return the shared SQLAlchemy engine.
    """

    return engine

  # ============================================================
# DATABASE SESSION ACCESS
# ============================================================

def get_database_session() -> Generator[Session, None, None]:

    """
    FastAPI-compatible database session dependency.

    Each request receives its own database session.
    Sessions are always closed after use.
    """

    db = SessionLocal()

    try:

        yield db

    except Exception:

        db.rollback()

        logger.exception(
            "Database session encountered an error."
        )

        raise

    finally:

        db.close()


# ============================================================
# CONTEXT-MANAGED DATABASE SESSION
# ============================================================

@contextmanager
def database_session():

    """
    Provide a database session for background jobs
    and internal application services.

    Automatically commits successful transactions
    and rolls back failed transactions.
    """

    db = SessionLocal()

    try:

        yield db

        db.commit()

    except Exception:

        db.rollback()

        logger.exception(
            "Database transaction failed."
        )

        raise

    finally:

        db.close()


# ============================================================
# DATABASE CONNECTION TEST
# ============================================================

def check_database_connection() -> bool:

    """
    Verify that the database accepts connections.
    """

    try:

        with engine.connect() as connection:

            connection.execute(
                text("SELECT 1")
            )

        return True

    except Exception:

        logger.exception(
            "Database connection health check failed."
        )

        return False


# ============================================================
# DATABASE INFORMATION
# ============================================================

def get_database_information() -> dict:

    """
    Return non-sensitive database information.
    """

    return {

        "engine": engine.dialect.name,

        "driver": engine.dialect.driver,

        "sqlite": IS_SQLITE,

        "postgresql": IS_POSTGRESQL,

        "pool_size": (
            engine.pool.size()
            if hasattr(engine.pool, "size")
            else None
        ),

        "checked_out_connections": (
            engine.pool.checkedout()
            if hasattr(engine.pool, "checkedout")
            else None
        ),

    }


# ============================================================
# DATABASE SESSION VALIDATION
# ============================================================

def validate_database_session(
    db: Session
) -> bool:

    """
    Check whether a SQLAlchemy session is usable.
    """

    if not isinstance(db, Session):

        return False

    try:

        db.execute(
            text("SELECT 1")
        )

        return True

    except Exception:

        logger.exception(
            "Database session validation failed."
        )

        return False


# ============================================================
# DATABASE ENGINE DISPOSAL
# ============================================================

def dispose_database_engine():

    """
    Release pooled database connections.

    Intended for application shutdown.
    """

    logger.info(
        "Disposing database engine."
    )

    engine.dispose()

# ============================================================
# MODEL DISCOVERY
# ============================================================

def import_database_models():

    """
    Import database models before creating tables.

    Importing models registers their tables with Base.metadata.
    """

    try:

        import database.models

        logger.info(
            "Database models imported successfully."
        )

        return True

    except ModuleNotFoundError as exc:

        if exc.name == "database.models":

            logger.warning(
                "Database models package has not been created yet."
            )

            return False

        raise


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_database():

    """
    Initialize the database schema.

    All model modules must be imported before create_all().

    IMPORTANT:
    create_all() creates missing tables but does not migrate
    existing tables. Production schema changes require
    a migration system.
    """

    logger.info(
        "Initializing COREENGINE database."
    )

    try:

        import_database_models()

        Base.metadata.create_all(
            bind=engine
        )

        if not check_database_connection():

            raise RuntimeError(
                "Database health check failed."
            )

        logger.info(
            "COREENGINE database initialized successfully."
        )

        return True

    except Exception:

        logger.exception(
            "COREENGINE database initialization failed."
        )

        raise


# ============================================================
# DATABASE STARTUP VALIDATION
# ============================================================

def validate_database_configuration() -> dict:

    """
    Validate database configuration and connectivity.
    """

    errors = []

    if not DATABASE_URL:

        errors.append(
            "DATABASE_URL is missing."
        )

    if APP_ENV == "production" and not IS_POSTGRESQL:

        errors.append(
            "Production requires PostgreSQL."
        )

    connection_available = check_database_connection()

    if not connection_available:

        errors.append(
            "Database connection is unavailable."
        )

    return {

        "valid": len(errors) == 0,

        "engine": engine.dialect.name,

        "environment": APP_ENV,

        "connection_available": connection_available,

        "errors": errors,

    }


# ============================================================
# DATABASE SHUTDOWN
# ============================================================

def shutdown_database():

    """
    Cleanly release database resources.
    """

    dispose_database_engine()

    logger.info(
        "COREENGINE database shutdown complete."
    )


# ============================================================
# DATABASE MODULE STATUS
# ============================================================

def database_status() -> dict:

    """
    Return database status for internal monitoring.
    """

    connected = check_database_connection()

    return {

        "status": (
            "online"
            if connected
            else "offline"
        ),

        "database_engine": engine.dialect.name,

        "environment": APP_ENV,

        "connection_available": connected,

        "configuration_valid": (
            validate_database_configuration()["valid"]
            if connected
            else False
        ),

    }
