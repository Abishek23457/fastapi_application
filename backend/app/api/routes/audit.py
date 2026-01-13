"""Audit log viewing endpoints (admin only)."""
from typing import Any, Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func, col

from app.api.deps import SessionDep, get_current_active_superuser
from app.models import AuditLog, AuditLogsPublic, User

router = APIRouter()


@router.get("/", response_model=AuditLogsPublic)
def get_audit_logs(
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_superuser)],
    skip: int = 0,
    limit: int = Query(default=100, le=100),
    action: str | None = None,
    resource_type: str | None = None,
) -> Any:
    """
    Retrieve audit logs (admin only).
    
    Supports filtering by action and resource_type.
    """
    # Build query
    statement = select(AuditLog)
    
    # Apply filters
    if action:
        statement = statement.where(col(AuditLog.action) == action)
    if resource_type:
        statement = statement.where(col(AuditLog.resource_type) == resource_type)
    
    # Get count
    count_statement = select(func.count()).select_from(AuditLog)
    if action:
        count_statement = count_statement.where(col(AuditLog.action) == action)
    if resource_type:
        count_statement = count_statement.where(col(AuditLog.resource_type) == resource_type)
    
    count = session.exec(count_statement).one()
    
    # Get paginated results (ordered by most recent first)
    statement = statement.offset(skip).limit(limit).order_by(col(AuditLog.created_at).desc())
    audit_logs = session.exec(statement).all()
    
    return AuditLogsPublic(data=audit_logs, count=count)


@router.get("/user/{user_id}", response_model=AuditLogsPublic)
def get_user_audit_logs(
    user_id: str,
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_superuser)],
    skip: int = 0,
    limit: int = Query(default=100, le=100),
) -> Any:
    """
    Retrieve audit logs for a specific user (admin only).
    """
    # Build query
    statement = select(AuditLog).where(col(AuditLog.user_id) == user_id)
    
    # Get count
    count_statement = select(func.count()).select_from(AuditLog).where(col(AuditLog.user_id) == user_id)
    count = session.exec(count_statement).one()
    
    # Get paginated results
    statement = statement.offset(skip).limit(limit).order_by(col(AuditLog.created_at).desc())
    audit_logs = session.exec(statement).all()
    
    return AuditLogsPublic(data=audit_logs, count=count)


@router.get("/actions", response_model=list[str])
def get_audit_actions(
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_superuser)],
) -> Any:
    """
    Get list of all unique actions in audit logs (admin only).
    Useful for filtering.
    """
    statement = select(AuditLog.action).distinct()
    actions = session.exec(statement).all()
    return list(actions)


@router.get("/resource-types", response_model=list[str])
def get_audit_resource_types(
    session: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_superuser)],
) -> Any:
    """
    Get list of all unique resource types in audit logs (admin only).
    Useful for filtering.
    """
    statement = select(AuditLog.resource_type).distinct()
    resource_types = session.exec(statement).all()
    return list(resource_types)
