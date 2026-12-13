
from contextlib import contextmanager

from database.connection import SessionLocal


@contextmanager
def database_transaction():

    db = SessionLocal()

    try:

        yield db

        db.commit()

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()


def database_session():

    return SessionLocal()
  
