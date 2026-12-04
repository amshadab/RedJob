import logging
from fastapi import FastAPI
from server.controllers.analyze_controller import router
from server.config import APP_NAME, APP_VERSION, ALLOWED_ORIGINS
from fastapi.middleware.cors import CORSMiddleware


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

app.include_router(router)

@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "application": APP_NAME
    }

