from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.init_db import create_tables
from app.api.v1.router import api_router


app = FastAPI(
    title=settings.app_name,
    description="AI-powered voice business operations agent",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    create_tables()


app.include_router(
    api_router,
    prefix="/api/v1"
)


@app.get("/")
def root():
    return {
        "application": "Lenden Voice",
        "message": "Speak. Transact. Done.",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }