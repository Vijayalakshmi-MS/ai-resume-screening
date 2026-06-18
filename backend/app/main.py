from fastapi import FastAPI
import logging

from app.routers.auth import router as auth_router
from app.routers.jobs import router as jobs_router
from app.routers.resumes import router as resumes_router
from app.routers.screening import router as screening_router
from app.routers.users import router as users_router

from app.core.database import (Base, engine)


logger = logging.getLogger("uvicorn.error")


app = FastAPI(title="AI HR Platform")
app.include_router(auth_router)
app.include_router(jobs_router)
app.include_router(resumes_router)
app.include_router(screening_router)
app.include_router(users_router)


@app.on_event("startup")
def on_startup():
	try:
		Base.metadata.create_all(bind=engine)
		logger.info("Database tables ensured (create_all completed).")
	except Exception as exc:
		logger.exception("Failed to create database tables on startup: %s", exc)


@app.get("/")
def root():
	return {"message": "AI HR Platform Running"}
