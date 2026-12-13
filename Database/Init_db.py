
from database.connection import (
    Base,
    engine,
    initialize_database
)

# Import models so SQLAlchemy registers their tables.
from database import models


def initialize():

    print("COREENGINE DATABASE INITIALIZATION")

    print("Creating database tables...")

    initialize_database()

    print("Database initialization complete.")

    print("Registered tables:")

    for table_name in Base.metadata.tables:

        print(f" - {table_name}")


if __name__ == "__main__":

    initialize()
