"""Health check endpoints for monitoring system status."""
import time
from typing import Any, Annotated

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.api.deps import SessionDep, get_current_active_superuser
from app.models import Message, User

router = APIRouter()


@router.get("/", response_model=dict[str, Any])
def health_check() -> dict[str, Any]:
    """
    Basic health check endpoint.
    Returns 200 if the service is running.
    """
    return {
        "status": "healthy",
        "service": "FastAPI Backend",
        "timestamp": time.time()
    }


@router.get("/db", response_model=dict[str, Any])
def health_check_db(session: SessionDep) -> dict[str, Any]:
    """
    Database health check.
    Verifies database connectivity.
    """
    try:
        # Simple query to check database connection
        statement = select(User).limit(1)
        session.exec(statement).first()
        
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": time.time()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": time.time()
        }


@router.get("/detailed", response_model=dict[str, Any])
def health_check_detailed(
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_superuser)]
) -> dict[str, Any]:
    """
    Detailed health check (admin only).
    Returns comprehensive system status.
    """
    try:
        # Count users
        user_count = len(session.exec(select(User)).all())
        
        return {
            "status": "healthy",
            "database": "connected",
            "statistics": {
                "total_users": user_count,
            },
            "timestamp": time.time()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": time.time()
        }
