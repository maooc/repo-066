from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_roles
from app.models.models import User, Role, MockProviderLog, AuditLog
from app.schemas.schemas import MockProviderLogResponse, AuditLogResponse

router = APIRouter()


@router.get("/mock-provider-logs", response_model=List[MockProviderLogResponse])
async def list_mock_provider_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR, Role.AUDITOR))
):
    logs = db.query(MockProviderLog).order_by(
        MockProviderLog.created_at.desc()
    ).offset(skip).limit(limit).all()
    return logs


@router.get("/audit-logs", response_model=List[AuditLogResponse])
async def list_audit_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.AUDITOR, Role.HR))
):
    logs = db.query(AuditLog).order_by(
        AuditLog.timestamp.desc()
    ).offset(skip).limit(limit).all()
    return logs
