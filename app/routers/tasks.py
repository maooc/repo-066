from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_roles
from app.models.models import (
    User, Role, HandoverTask, TaskStatus, OffboardingRequest, OffboardingStatus
)
from app.schemas.schemas import HandoverTaskResponse, HandoverTaskComplete
from app.services.services import OffboardingStateMachine, AuditService

router = APIRouter()


@router.get("/my", response_model=List[HandoverTaskResponse])
async def list_my_tasks(
    status: TaskStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.MANAGER, Role.ADMIN_IT, Role.ADMIN_OFFICE))
):
    query = db.query(HandoverTask).filter(
        HandoverTask.assignee_id == current_user.id
    )
    
    if status:
        query = query.filter(HandoverTask.status == status)
    
    tasks = query.order_by(HandoverTask.created_at.desc()).all()
    
    return tasks


@router.post("/{task_id}/complete", response_model=HandoverTaskResponse)
async def complete_task(
    task_id: int,
    request: HandoverTaskComplete = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.MANAGER, Role.ADMIN_IT, Role.ADMIN_OFFICE))
):
    task = db.query(HandoverTask).filter(HandoverTask.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在"
        )
    
    if task.assignee_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="您无权处理此任务"
        )
    
    if task.status == TaskStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该任务已完成"
        )
    
    task.status = TaskStatus.COMPLETED
    task.completed_by = current_user.id
    task.completed_at = datetime.utcnow()
    
    if request and request.remarks:
        task.remarks = request.remarks
    
    db.commit()
    db.refresh(task)
    
    offboarding = db.query(OffboardingRequest).filter(
        OffboardingRequest.id == task.offboarding_request_id
    ).first()
    
    if offboarding and offboarding.status == OffboardingStatus.HANDOVER:
        all_tasks = offboarding.handover_tasks
        if OffboardingStateMachine.check_ready_to_close(all_tasks):
            offboarding.status = OffboardingStatus.READY_TO_CLOSE
            db.commit()
    
    AuditService.log_complete_task(db, current_user.id, task)
    
    return task
