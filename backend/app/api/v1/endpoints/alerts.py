"""
Alert management endpoints for IoT SaaS Platform

Handles alert rules, notifications,
and alert history operations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.core.auth import get_current_user
from app.models.user import User
from app.schemas.alert import AlertRuleCreate, AlertRuleUpdate, AlertResponse
from app.services.alert_service import AlertService

router = APIRouter()


@router.get("/rules", response_model=List[AlertResponse])
async def get_alert_rules(
    skip: int = Query(0, ge=0, description="Number of rules to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum rules to return"),
    device_id: Optional[str] = Query(None, description="Filter by device ID"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get alert rules for current user.
    
    Query parameters:
    - skip: Number of rules to skip (pagination)
    - limit: Maximum number of rules to return
    - device_id: Filter by device ID
    - is_active: Filter by active status
    
    Returns list of alert rules.
    """
    alert_service = AlertService(db)
    rules = await alert_service.get_user_alert_rules(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        device_id=device_id,
        is_active=is_active
    )
    
    return rules


@router.post("/rules", response_model=AlertResponse)
async def create_alert_rule(
    rule_data: AlertRuleCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Create new alert rule.
    
    Body parameters:
    - name: Rule name
    - description: Rule description
    - device_id: Device ID to monitor
    - metric: Metric to monitor (temperature/humidity/voltage)
    - condition: Alert condition (gt/lt/eq)
    - threshold: Alert threshold value
    - severity: Alert severity (low/medium/high/critical)
    - notification_channels: List of notification channels
    
    Returns created alert rule.
    """
    alert_service = AlertService(db)
    rule = await alert_service.create_rule(rule_data, current_user.id)
    return rule


@router.get("/rules/{rule_id}", response_model=AlertResponse)
async def get_alert_rule(
    rule_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get alert rule by ID.
    
    Path parameters:
    - rule_id: Alert rule ID
    
    Returns alert rule details.
    """
    alert_service = AlertService(db)
    rule = await alert_service.get_user_alert_rule(rule_id, current_user.id)
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert rule not found"
        )
    
    return rule


@router.put("/rules/{rule_id}", response_model=AlertResponse)
async def update_alert_rule(
    rule_id: int,
    rule_data: AlertRuleUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update alert rule.
    
    Path parameters:
    - rule_id: Alert rule ID
    
    Body parameters:
    - name: Rule name
    - description: Rule description
    - is_active: Rule active status
    - threshold: Alert threshold
    - notification_channels: Notification channels
    
    Returns updated alert rule.
    """
    alert_service = AlertService(db)
    
    # Check if user owns the rule
    existing_rule = await alert_service.get_user_alert_rule(rule_id, current_user.id)
    if not existing_rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert rule not found"
        )
    
    rule = await alert_service.update_rule(rule_id, rule_data)
    return rule


@router.delete("/rules/{rule_id}")
async def delete_alert_rule(
    rule_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete alert rule.
    
    Path parameters:
    - rule_id: Alert rule ID
    
    Returns success message.
    """
    alert_service = AlertService(db)
    
    # Check if user owns the rule
    existing_rule = await alert_service.get_user_alert_rule(rule_id, current_user.id)
    if not existing_rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert rule not found"
        )
    
    success = await alert_service.delete_rule(rule_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete alert rule"
        )
    
    return {"message": "Alert rule deleted successfully"}


@router.get("/history")
async def get_alert_history(
    skip: int = Query(0, ge=0, description="Number of alerts to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum alerts to return"),
    device_id: Optional[str] = Query(None, description="Filter by device ID"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    start_time: Optional[str] = Query(None, description="Start time filter"),
    end_time: Optional[str] = Query(None, description="End time filter"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get alert history.
    
    Query parameters:
    - skip: Number of alerts to skip (pagination)
    - limit: Maximum number of alerts to return
    - device_id: Filter by device ID
    - severity: Filter by severity level
    - start_time: Start time filter (ISO 8601)
    - end_time: End time filter (ISO 8601)
    
    Returns list of triggered alerts.
    """
    alert_service = AlertService(db)
    alerts = await alert_service.get_alert_history(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        device_id=device_id,
        severity=severity,
        start_time=start_time,
        end_time=end_time
    )
    
    return {
        "alerts": alerts,
        "count": len(alerts),
        "filters": {
            "device_id": device_id,
            "severity": severity,
            "start_time": start_time,
            "end_time": end_time
        }
    }


@router.post("/test")
async def test_alert_rule(
    rule_data: AlertRuleCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Test alert rule without saving.
    
    Body parameters:
    - rule_data: Alert rule configuration to test
    
    Returns test results.
    """
    alert_service = AlertService(db)
    
    # Test the rule with current device data
    test_result = await alert_service.test_rule(rule_data, current_user.id)
    
    return {
        "test_result": test_result,
        "rule": rule_data.dict(),
        "timestamp": "2024-01-01T00:00:00Z"
    }
