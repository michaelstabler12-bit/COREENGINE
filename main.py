"""
COREENGINE
Business Operations and Integrated Cybersecurity Platform

Main application entry point.

Architecture:
- Multi-company business operations
- Company and employee management
- Customer and supplier management
- Inventory and order processing
- Financial operations
- Business automation
- API integrations
- COREGUARD defensive security
- Audit logging and monitoring
- Centralized operator administration
"""

import os
import sys
import uuid
import logging
import importlib
import pkgutil

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

APP_NAME = "COREENGINE"
APP_VERSION = "1.0.0"

APP_ENV = os.getenv("APP_ENV", "development")

DEBUG = os.getenv("APP_DEBUG", "false").lower() == "true"

API_PREFIX = os.getenv("API_PREFIX", "/api/v1")

START_TIME = datetime.now(timezone.utc)


# ============================================================
# LOGGING
# ============================================================

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(
            LOG_DIR / "coreengine.log",
            encoding="utf-8"
        )
    ]
)

logger = logging.getLogger("COREENGINE")


# ============================================================
# REQUEST TRACKING MIDDLEWARE
# ============================================================

class RequestTrackingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        request_id = str(uuid.uuid4())

        request.state.request_id = request_id

        started = datetime.now(timezone.utc)

        try:

            response = await call_next(request)

            elapsed = (
                datetime.now(timezone.utc) - started
            ).total_seconds()

            response.headers["X-Request-ID"] = request_id

            logger.info(
                "REQUEST | %s | %s | %s | %.4fs",
                request.method,
                request.url.path,
                response.status_code,
                elapsed
            )

            return response

        except Exception:

            logger.exception(
                "REQUEST FAILED | %s | %s | %s",
                request.method,
                request.url.path,
                request_id
            )

            raise


# ============================================================
# SECURITY HEADERS MIDDLEWARE
# ============================================================

class SecurityHeadersMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        response = await call_next(request)

        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["X-Frame-Options"] = "DENY"

        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )

        response.headers["Cache-Control"] = "no-store"

        if APP_ENV.lower() == "production":
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )

        return response


# ============================================================
# API ROUTER DISCOVERY
# ============================================================

def register_api_routes(application):

    routes_directory = BASE_DIR / "api" / "routes"

    if not routes_directory.exists():

        logger.warning(
            "API route directory does not exist yet."
        )

        return

    if not (BASE_DIR / "api" / "__init__.py").exists():

        logger.warning(
            "API package initialization is missing."
        )

        return

    if not (routes_directory / "__init__.py").exists():

        logger.warning(
            "API routes package initialization is missing."
        )

        return

    discovered_routes = []

    try:

        import api.routes

        for module_info in pkgutil.iter_modules(
            api.routes.__path__
        ):

            module_name = module_info.name

            if module_name.startswith("_"):
                continue

            module_path = f"api.routes.{module_name}"

            module = importlib.import_module(module_path)

            router = getattr(module, "router", None)

            if router is None:
                continue

            application.include_router(
                router,
                prefix=API_PREFIX
            )

            discovered_routes.append(module_name)

            logger.info(
                "API ROUTE REGISTERED: %s",
                module_name
            )

    except Exception:

        logger.exception(
            "Failed to register API routes."
        )

        raise

    logger.info(
        "API ROUTE DISCOVERY COMPLETE: %s modules",
        len(discovered_routes)
    )


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_application_database():

    try:

        from database.connection import initialize_database

        # Import models so SQLAlchemy registers all tables.
        import database.models

        initialize_database()

        logger.info(
            "DATABASE INITIALIZATION COMPLETE"
        )

    except ModuleNotFoundError as error:

        if error.name and error.name.startswith("database"):
            logger.warning(
                "Database modules are not installed yet."
            )
            return

        raise

    except Exception:

        logger.exception(
            "DATABASE INITIALIZATION FAILED"
        )

        raise


# ============================================================
# APPLICATION LIFECYCLE
# ============================================================

@asynccontextmanager
async def lifespan(application: FastAPI):

    logger.info("=" * 60)
    logger.info("STARTING COREENGINE")
    logger.info("VERSION: %s", APP_VERSION)
    logger.info("ENVIRONMENT: %s", APP_ENV)
    logger.info("=" * 60)

    initialize_application_database()

    register_api_routes(application)

    application.state.started_at = datetime.now(timezone.utc)

    application.state.system_status = "operational"

    logger.info("COREENGINE STARTUP COMPLETE")

    yield

    application.state.system_status = "shutting_down"

    logger.info("COREENGINE SHUTDOWN INITIATED")

    logger.info("COREENGINE SHUTDOWN COMPLETE")


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title=APP_NAME,

    description=(
        "Centralized multi-company business operations "
        "and integrated defensive cybersecurity platform."
    ),

    version=APP_VERSION,

    debug=DEBUG,

    lifespan=lifespan,

    docs_url="/docs",

    redoc_url="/redoc",

    openapi_url="/openapi.json"
)


# ============================================================
# MIDDLEWARE REGISTRATION
# ============================================================

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8000"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS"
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Request-ID"
    ]
)

app.add_middleware(
    SecurityHeadersMiddleware
)

app.add_middleware(
    RequestTrackingMiddleware
)


# ============================================================
# GLOBAL EXCEPTION HANDLER
# ============================================================

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    error: Exception
):

    request_id = getattr(
        request.state,
        "request_id",
        "unknown"
    )

    logger.exception(
        "UNHANDLED APPLICATION ERROR | REQUEST: %s",
        request_id
    )

    message = (
        str(error)
        if DEBUG
        else "An internal server error occurred."
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "internal_server_error",
            "message": message,
            "request_id": request_id
        }
    )


# ============================================================
# ROOT ENDPOINT
# ============================================================

@app.get("/", tags=["System"])
async def root():

    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "description": "Business Operations Platform",
        "status": "online",
        "environment": APP_ENV,
        "documentation": "/docs",
        "api": API_PREFIX
    }


# ============================================================
# HEALTH ENDPOINT
# ============================================================

@app.get("/health", tags=["System"])
async def health():

    return {
        "application": APP_NAME,
        "status": "healthy",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "version": APP_VERSION
    }


# ============================================================
# READINESS ENDPOINT
# ============================================================

@app.get("/ready", tags=["System"])
async def readiness():

    database_status = "unknown"

    try:

        from database.connection import check_database

        result = check_database()

        database_status = (
            "healthy"
            if result.get("connected")
            else "unhealthy"
        )

    except Exception:

        database_status = "unavailable"

    ready = database_status == "healthy"

    return JSONResponse(
        status_code=200 if ready else 503,
        content={
            "application": APP_NAME,
            "ready": ready,
            "components": {
                "database": database_status
            },
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }
    )


# ============================================================
# SYSTEM INFORMATION
# ============================================================

@app.get("/system/info", tags=["System"])
async def system_information():

    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": APP_ENV,
        "api_prefix": API_PREFIX,
        "features": {
            "business_operations": True,
            "multi_company_architecture": True,
            "centralized_administration": True,
            "cybersecurity_subsystem": True,
            "audit_logging": True,
            "automation_engine": True,
            "integration_framework": True,
            "reporting_engine": True
        }
    }


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        reload=DEBUG
    )
