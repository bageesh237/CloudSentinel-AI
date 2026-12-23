import os
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from lib.db import db, ensure_indexes
from routers.cloudsentinel import (
    ensure_demo_data,
    monitoring_mode,
    router as cloudsentinel_router,
)

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        mode = monitoring_mode()
        await db.connect(mode)
        await ensure_indexes(mode)
        if mode == "demo":
            await ensure_demo_data()
        yield
    finally:
        db.close()

app = FastAPI(title="CloudSentinel AI API", version="1.0.0", lifespan=lifespan)
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])
api_router = APIRouter(prefix="/api")
api_router.include_router(cloudsentinel_router)
app.include_router(api_router)

@app.get("/")
async def root():
    return {"service": "CloudSentinel AI API", "docs": "/docs"}
