"""Audit logging utilities for tracking user actions."""
import uuid
from typing import Any

from fastapi import Request
from sqlmodel import Session

from app.models import AuditLog, AuditLogCreate, User


def create_audit_log(
    session: Session,
    action: str,
    resource_type: str,
    user: User | None = None,
    resource_id: str | None = None,
    details: str | None = None,
    request: Request | None = None,
) -> AuditLog:
    """
    Create an audit log entry.
    
    Args:
        session: Database session
        action: Action performed (e.g., "create", "update", "delete", "login")
        resource_type: Type of resource (e.g., "user", "item", "file")
        user: User who performed the action (optional for anonymous actions)
        resource_id: ID of the resource affected (optional)
        details: Additional details about the action (optional)
        request: FastAPI request object to extract IP and user agent (optional)
    
    Returns:
        Created AuditLog instance
    """
    ip_address = None
    user_agent = None
    
    if request:
        # Extract IP address
        ip_address = request.client.host if request.client else None
        
        # Extract user agent
        user_agent = request.headers.get("user-agent")
    
    audit_log_data = AuditLogCreate(
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
        user_agent=user_agent,
        user_id=user.id if user else None,
    )
    
    audit_log = AuditLog.model_validate(audit_log_data)
    session.add(audit_log)
    session.commit()
    session.refresh(audit_log)
    
    return audit_log


def log_login(session: Session, user: User, request: Request, success: bool = True) -> AuditLog:
    """Log a login attempt."""
    action = "login_success" if success else "login_failed"
    details = f"User {user.email} logged in successfully" if success else f"Failed login attempt for {user.email}"
    
    return create_audit_log(
        session=session,
        action=action,
        resource_type="authentication",
        user=user if success else None,
        details=details,
        request=request,
    )


def log_item_action(
    session: Session,
    user: User,
    action: str,
    item_id: uuid.UUID,
    request: Request | None = None,
) -> AuditLog:
    """Log an item-related action."""
    return create_audit_log(
        session=session,
        action=action,
        resource_type="item",
        user=user,
        resource_id=str(item_id),
        request=request,
    )


def log_user_action(
    session: Session,
    user: User,
    action: str,
    target_user_id: uuid.UUID,
    request: Request | None = None,
) -> AuditLog:
    """Log a user management action."""
    return create_audit_log(
        session=session,
        action=action,
        resource_type="user",
        user=user,
        resource_id=str(target_user_id),
        request=request,
    )


def log_file_action(
    session: Session,
    user: User,
    action: str,
    file_id: uuid.UUID,
    filename: str | None = None,
    request: Request | None = None,
) -> AuditLog:
    """Log a file-related action."""
    details = f"File: {filename}" if filename else None
    
    return create_audit_log(
        session=session,
        action=action,
        resource_type="file",
        user=user,
        resource_id=str(file_id),
        details=details,
        request=request,
    )
