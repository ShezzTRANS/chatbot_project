"""
main.py — FastAPI application entry point.

What's new vs the original:
  - Request logging middleware (every request logged automatically)
  - /health endpoint (lets you check if API + DB are alive)
  - Proper HTTP error responses (not raw Python exceptions)
  - Startup/shutdown lifecycle logging
  - CORS headers for frontend access
"""

import httpx
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import database
import models
import schemas
import chat
from config import config
from logger import log
from middleware import RequestLoggingMiddleware
from database import check_db_connection

# ── App setup ─────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Chatbot API",
    description="Production-ready chatbot with Ollama + PostgreSQL",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Middleware ────────────────────────────────────────────────────────────────

app.add_middleware(RequestLoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if not config.is_production else ["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Lifecycle events ──────────────────────────────────────────────────────────

@app.on_event("startup")
def on_startup():
    log.info("Starting Chatbot API (env=%s, port=%s)", config.API_ENV, config.API_PORT)
    models.Base.metadata.create_all(bind=database.engine)
    log.info("Database tables ready")


@app.on_event("shutdown")
def on_shutdown():
    log.info("Shutting down Chatbot API")


# ── Health check ──────────────────────────────────────────────────────────────

@app.get("/health", tags=["System"])
def health_check():
    """
    Returns the live status of the API and its dependencies.
    Use this to monitor whether everything is running correctly.
    """
    db_ok = check_db_connection()

    ollama_ok = False
    try:
        resp = httpx.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=3.0)
        ollama_ok = resp.status_code == 200
    except Exception:
        ollama_ok = False

    overall = "ok" if (db_ok and ollama_ok) else "degraded"

    return {
        "status": overall,
        "version": "2.0.0",
        "environment": config.API_ENV,
        "services": {
            "database": "ok" if db_ok else "unreachable",
            "ollama": "ok" if ollama_ok else "unreachable",
        },
    }


# ── Users ─────────────────────────────────────────────────────────────────────

@app.post("/users", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(body: schemas.UserCreate, db: Session = Depends(database.get_db)):
    """Create a new user. Returns 409 if the user_id already exists."""
    existing = db.query(models.User).filter(models.User.user_id == body.user_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User '{body.user_id}' already exists.",
        )

    user = models.User(user_id=body.user_id)
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except Exception as exc:
        db.rollback()
        log.error("Failed to create user '%s': %s", body.user_id, exc)
        raise HTTPException(status_code=500, detail="Could not create user.")

    log.info("Created user: %s", body.user_id)
    return user


# ── Chat ──────────────────────────────────────────────────────────────────────

@app.post("/chat", response_model=schemas.ChatResponse, tags=["Chat"])
def chat_endpoint(body: schemas.ChatRequest, db: Session = Depends(database.get_db)):
    """
    Send a chat message and get an AI response.
    Automatically loads conversation history for context.
    """
    user = db.query(models.User).filter(models.User.user_id == body.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"User '{body.user_id}' not found.")

    recent_messages = (
        db.query(models.Message)
        .filter(models.Message.session_id == body.session_id)
        .order_by(models.Message.timestamp.desc())
        .limit(config.MAX_HISTORY_MESSAGES)
        .all()
    )

    history = [
        {"role": msg.role, "content": msg.content}
        for msg in reversed(recent_messages)
    ]
    history.append({"role": "user", "content": body.message})

    try:
        ai_response = chat.get_response(
            history=history,
            model=body.model,
            temperature=body.temperature,
        )
    except httpx.ConnectError:
        log.error("Ollama is not reachable at %s", config.OLLAMA_BASE_URL)
        raise HTTPException(
            status_code=503,
            detail="AI service is currently unavailable. Please try again shortly.",
        )
    except Exception as exc:
        log.error("Ollama error: %s", exc)
        raise HTTPException(status_code=500, detail="AI service returned an error.")

    try:
        db.add(models.Message(
            session_id=body.session_id,
            user_id=body.user_id,
            role="user",
            content=body.message,
            model=body.model,
        ))
        db.add(models.Message(
            session_id=body.session_id,
            user_id=body.user_id,
            role="assistant",
            content=ai_response,
            model=body.model,
        ))
        db.commit()
    except Exception as exc:
        db.rollback()
        log.warning("Could not save messages to DB: %s", exc)

    log.info("Chat response sent to user '%s' (session: %s)", body.user_id, body.session_id)

    return schemas.ChatResponse(
        user_id=body.user_id,
        session_id=body.session_id,
        response=ai_response,
        model=body.model,
    )
