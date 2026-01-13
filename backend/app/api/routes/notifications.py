"""Notification endpoints for user notifications."""
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func, col

from app.api.deps import SessionDep, CurrentUser
from app.models import (
    Notification,
    NotificationCreate,
    NotificationPublic,
    NotificationsPublic,
    NotificationUpdate,
    Message,
    User,
)

router = APIRouter()


@router.get("/", response_model=NotificationsPublic)
def get_notifications(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = Query(default=50, le=100),
    unread_only: bool = False,
) -> Any:
    """
    Retrieve notifications for the current user.
    """
    # Build query
    statement = select(Notification).where(Notification.user_id == current_user.id)
    
    if unread_only:
        statement = statement.where(Notification.is_read == False)
    
    # Get count
    count_statement = select(func.count()).select_from(Notification).where(
        Notification.user_id == current_user.id
    )
    if unread_only:
        count_statement = count_statement.where(Notification.is_read == False)
    
    count = session.exec(count_statement).one()
    
    # Get paginated results (most recent first)
    statement = statement.offset(skip).limit(limit).order_by(col(Notification.created_at).desc())
    notifications = session.exec(statement).all()
    
    return NotificationsPublic(data=notifications, count=count)


@router.get("/unread-count", response_model=dict[str, int])
def get_unread_count(
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Get count of unread notifications for the current user.
    """
    count_statement = (
        select(func.count())
        .select_from(Notification)
        .where(Notification.user_id == current_user.id)
        .where(Notification.is_read == False)
    )
    count = session.exec(count_statement).one()
    
    return {"unread_count": count}


@router.patch("/{notification_id}", response_model=NotificationPublic)
def mark_notification_as_read(
    notification_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Mark a notification as read.
    """
    notification = session.get(Notification, notification_id)
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    # Check ownership
    if notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    notification.is_read = True
    session.add(notification)
    session.commit()
    session.refresh(notification)
    
    return notification


@router.post("/mark-all-read", response_model=Message)
def mark_all_as_read(
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Mark all notifications as read for the current user.
    """
    statement = (
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .where(Notification.is_read == False)
    )
    notifications = session.exec(statement).all()
    
    for notification in notifications:
        notification.is_read = True
        session.add(notification)
    
    session.commit()
    
    return Message(message=f"Marked {len(notifications)} notifications as read")


@router.delete("/{notification_id}", response_model=Message)
def delete_notification(
    notification_id: uuid.UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """
    Delete a notification.
    """
    notification = session.get(Notification, notification_id)
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    # Check ownership
    if notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    session.delete(notification)
    session.commit()
    
    return Message(message="Notification deleted successfully")


@router.post("/", response_model=NotificationPublic)
def create_notification(
    *,
    session: SessionDep,
    notification_in: NotificationCreate,
    current_user: CurrentUser,
) -> Any:
    """
    Create a new notification (for testing or admin use).
    Note: In production, notifications are typically created by system events.
    """
    # Only allow creating notifications for yourself unless you're a superuser
    if notification_in.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    notification = Notification.model_validate(notification_in)
    session.add(notification)
    session.commit()
    session.refresh(notification)
    
    return notification
