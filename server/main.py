from fastapi import FastAPI
from server.config import APP_NAME,APP_VERSION
from server.controllers.analyze_controller import router

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
)

app.include_router(router)

@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "application": APP_NAME
    }

