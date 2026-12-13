
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from core.config import settings

app = FastAPI(
    title="COREENGINE",
    description=(
        "Business Operations and "
        "Integrated Cybersecurity Platform"
    ),
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "system": "COREENGINE",
        "status": "operational",
        "security": "COREGUARD enabled"
    }


@app.get("/health")
def health():
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "application": settings.APP_NAME,
            "environment": settings.APP_ENV
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
