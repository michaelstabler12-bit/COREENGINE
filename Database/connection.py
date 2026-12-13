
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from core.config import settings


DATABASE_URL = settings.DATABASE_URL

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {
        "check_same_thread": False
    }

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    echo=False
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

Base = declarative_base()


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


def initialize_database():

    Base.metadata.create_all(bind=engine)


def check_database():

    from sqlalchemy import text

    try:
        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return {
            "connected": True,
            "database": DATABASE_URL.split("://")[0]
        }

    except Exception as error:

        return {
            "connected": False,
            "error": str(error)
        }
