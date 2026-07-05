from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import Base, engine
from .routers import auth, movies, shows, bookings

# Create all tables on startup (fine for SQLite / dev; use Alembic for prod migrations)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Ticket Booking System",
    description="A movie ticket booking API built with FastAPI + SQLite",
    version="1.0.0",
)

# Dev-only: allow the static frontend (opened from any origin/file) to call the API.
# Lock this down to your actual frontend origin before deploying.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(movies.router)
app.include_router(shows.router)
app.include_router(bookings.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Ticket Booking System API is running"}
