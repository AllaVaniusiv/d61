"""
Organization management endpoints for IoT SaaS Platform

Handles organization creation, management,
and multi-tenant operations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.core.auth import get_current_user
from app.models.user import User
from app.schemas.organization import OrganizationCreate, OrganizationUpdate, OrganizationResponse
from app.services.organization_service import OrganizationService

router = APIRouter()


@router.get("/", response_model=List[OrganizationResponse])
async def get_organizations(
    skip: int = Query(0, ge=0, description="Number of organizations to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum organizations to return"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get organizations for current user.
    
    Query parameters:
    - skip: Number of organizations to skip (pagination)
    - limit: Maximum number of organizations to return
    
    Returns list of organizations user belongs to.
    """
    org_service = OrganizationService(db)
    organizations = await org_service.get_user_organizations(
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    
    return organizations


@router.post("/", response_model=OrganizationResponse)
async def create_organization(
    org_data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Create new organization.
    
    Body parameters:
    - name: Organization name
    - description: Organization description
    - plan: Subscription plan (starter/professional/enterprise)
    
    Returns created organization information.
    """
    org_service = OrganizationService(db)
    
    # Check if user can create more organizations
    user_orgs = await org_service.get_user_organizations(current_user.id, limit=0, skip=0)
    if len(user_orgs) >= 3:  # Limit organizations per user
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum number of organizations reached"
        )
    
    organization = await org_service.create(org_data, current_user.id)
    return organization


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get organization by ID.
    
    Path parameters:
    - org_id: Organization ID
    
    Returns organization details if user has access.
    """
    org_service = OrganizationService(db)
    organization = await org_service.get_user_organization(org_id, current_user.id)
    
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    return organization


@router.put("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: int,
    org_data: OrganizationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Update organization information.
    
    Path parameters:
    - org_id: Organization ID
    
    Body parameters:
    - name: Organization name
    - description: Organization description
    - settings: Organization settings
    
    Returns updated organization information.
    """
    org_service = OrganizationService(db)
    
    # Check if user has access to organization
    existing_org = await org_service.get_user_organization(org_id, current_user.id)
    if not existing_org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    # Check if user is admin of organization
    if not await org_service.is_user_admin(org_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    organization = await org_service.update(org_id, org_data)
    return organization


@router.delete("/{org_id}")
async def delete_organization(
    org_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete organization.
    
    Path parameters:
    - org_id: Organization ID
    
    Returns success message if organization was deleted.
    """
    org_service = OrganizationService(db)
    
    # Check if user is admin of organization
    if not await org_service.is_user_admin(org_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    success = await org_service.delete(org_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete organization"
        )
    
    return {"message": "Organization deleted successfully"}


@router.get("/{org_id}/members")
async def get_organization_members(
    org_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get organization members.
    
    Path parameters:
    - org_id: Organization ID
    
    Returns list of organization members.
    """
    org_service = OrganizationService(db)
    
    # Check if user has access to organization
    if not await org_service.get_user_organization(org_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    members = await org_service.get_organization_members(org_id)
    return {
        "organization_id": org_id,
        "members": members
    }


@router.post("/{org_id}/invite")
async def invite_user(
    org_id: int,
    email: str,
    role: str = "member",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Invite user to organization.
    
    Path parameters:
    - org_id: Organization ID
    
    Body parameters:
    - email: User email to invite
    - role: Role in organization (admin/member)
    
    Returns invitation status.
    """
    org_service = OrganizationService(db)
    
    # Check if user is admin of organization
    if not await org_service.is_user_admin(org_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # TODO: Implement invitation system with email sending
    return {
        "message": "Invitation sent successfully",
        "email": email,
        "organization_id": org_id,
        "role": role
    }
