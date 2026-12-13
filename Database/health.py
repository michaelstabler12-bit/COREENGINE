
from database.connection import check_database


def database_health():

    result = check_database()

    if result["connected"]:

        return {
            "component": "database",
            "status": "healthy",
            "database": result["database"]
        }

    return {
        "component": "database",
        "status": "unhealthy",
        "error": result.get("error", "Unknown error")
    }


if __name__ == "__main__":

    print(database_health())
