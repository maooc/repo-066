from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_roles
from app.models.models import (
    User, Role, OffboardingRequest, OffboardingStatus, Employee,
    HandoverTask, TaskType, TaskStatus
)
from app.schemas.schemas import (
    OffboardingRequestCreate, OffboardingRequestResponse, OffboardingRequestDetail,
    HandoverTasksSummary
)
from app.services.services import (
    OffboardingStateMachine, AuditService, MockAccountProvider, StateMachineError
)

router = APIRouter()


def find_user_by_role(db: Session, role: Role) -> Optional[User]:
    return db.query(User).filter(User.role == role, User.is_active == 1).first()


def create_handover_tasks(
    db: Session,
    offboarding_request_id: int,
    employee: Employee
) -> List[HandoverTask]:
    tasks = []
    
    manager_handover = HandoverTask(
        offboarding_request_id=offboarding_request_id,
        task_type=TaskType.MANAGER_HANDOVER,
        assignee_role=Role.MANAGER,
        assignee_id=employee.manager_id,
        status=TaskStatus.PENDING
    )
    tasks.append(manager_handover)
    
    office_user = find_user_by_role(db, Role.ADMIN_OFFICE)
    office_handover = HandoverTask(
        offboarding_request_id=offboarding_request_id,
        task_type=TaskType.OFFICE_ASSET,
        assignee_role=Role.ADMIN_OFFICE,
        assignee_id=office_user.id if office_user else None,
        status=TaskStatus.PENDING
    )
    tasks.append(office_handover)
    
    it_user = find_user_by_role(db, Role.ADMIN_IT)
    it_handover = HandoverTask(
        offboarding_request_id=offboarding_request_id,
        task_type=TaskType.IT_PERMISSION,
        assignee_role=Role.ADMIN_IT,
        assignee_id=it_user.id if it_user else None,
        status=TaskStatus.PENDING
    )
    tasks.append(it_handover)
    
    for task in tasks:
        db.add(task)
    
    db.commit()
    
    for task in tasks:
        db.refresh(task)
    
    return tasks


@router.post("/", response_model=OffboardingRequestResponse, status_code=status.HTTP_201_CREATED)
async def initiate_offboarding(
    request: OffboardingRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR))
):
    employee = db.query(Employee).filter(Employee.id == request.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="员工不存在"
        )
    
    if not employee.manager_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该员工未设置直接主管，无法发起离职流程"
        )
    
    existing_active = db.query(OffboardingRequest).filter(
        OffboardingRequest.employee_id == request.employee_id,
        OffboardingRequest.status.in_([
            OffboardingStatus.DRAFT,
            OffboardingStatus.HANDOVER,
            OffboardingStatus.READY_TO_CLOSE
        ])
    ).first()
    
    if existing_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该员工已有进行中的离职申请"
        )
    
    offboarding = OffboardingRequest(
        employee_id=request.employee_id,
        last_workday=request.last_workday,
        reason=request.reason,
        status=OffboardingStatus.HANDOVER,
        initiated_by=current_user.id
    )
    
    db.add(offboarding)
    db.commit()
    db.refresh(offboarding)
    
    create_handover_tasks(db, offboarding.id, employee)
    
    AuditService.log_initiate_offboarding(db, current_user.id, offboarding)
    
    return offboarding


@router.get("/", response_model=List[OffboardingRequestResponse])
async def list_offboardings(
    skip: int = 0,
    limit: int = 100,
    status: OffboardingStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR, Role.AUDITOR))
):
    query = db.query(OffboardingRequest)
    
    if status:
        query = query.filter(OffboardingRequest.status == status)
    
    offboardings = query.order_by(
        OffboardingRequest.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return offboardings


def calculate_handover_tasks_summary(tasks: List[HandoverTask]) -> HandoverTasksSummary:
    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
    pending_tasks = total_tasks - completed_tasks
    all_tasks_completed = total_tasks > 0 and pending_tasks == 0
    
    return HandoverTasksSummary(
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        all_tasks_completed=all_tasks_completed
    )


@router.get("/{offboarding_id}", response_model=OffboardingRequestDetail)
async def get_offboarding(
    offboarding_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR, Role.MANAGER, Role.ADMIN_IT, Role.ADMIN_OFFICE, Role.AUDITOR))
):
    offboarding = db.query(OffboardingRequest).filter(
        OffboardingRequest.id == offboarding_id
    ).first()
    
    if not offboarding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="离职申请不存在"
        )
    
    summary = calculate_handover_tasks_summary(offboarding.handover_tasks)
    
    detail = OffboardingRequestDetail.model_validate(offboarding)
    return detail.model_copy(update={"handover_tasks_summary": summary})


@router.post("/{offboarding_id}/close", response_model=OffboardingRequestResponse)
async def close_offboarding(
    offboarding_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR))
):
    offboarding = db.query(OffboardingRequest).filter(
        OffboardingRequest.id == offboarding_id
    ).first()
    
    if not offboarding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="离职申请不存在"
        )
    
    if offboarding.status == OffboardingStatus.HANDOVER:
        tasks = offboarding.handover_tasks
        if not OffboardingStateMachine.check_ready_to_close(tasks):
            pending_tasks = [
                t.task_type.value for t in tasks if t.status == TaskStatus.PENDING
            ]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"还有未完成的交接任务: {pending_tasks}"
            )
        
        offboarding.status = OffboardingStatus.READY_TO_CLOSE
        db.commit()
        db.refresh(offboarding)
    
    try:
        OffboardingStateMachine.validate_transition(
            offboarding.status, OffboardingStatus.CLOSED
        )
    except StateMachineError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    employee = offboarding.employee
    
    MockAccountProvider.revoke(
        db=db,
        employee_id=employee.id,
        employee_external_id=employee.employee_id,
        triggered_by=current_user.id
    )
    
    offboarding.status = OffboardingStatus.CLOSED
    offboarding.closed_by = current_user.id
    offboarding.closed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(offboarding)
    
    AuditService.log_close_offboarding(db, current_user.id, offboarding)
    
    return offboarding


@router.post("/{offboarding_id}/cancel", response_model=OffboardingRequestResponse)
async def cancel_offboarding(
    offboarding_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR))
):
    offboarding = db.query(OffboardingRequest).filter(
        OffboardingRequest.id == offboarding_id
    ).first()
    
    if not offboarding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="离职申请不存在"
        )
    
    previous_status = offboarding.status
    
    try:
        OffboardingStateMachine.validate_transition(
            offboarding.status, OffboardingStatus.CANCELLED
        )
    except StateMachineError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    offboarding.status = OffboardingStatus.CANCELLED
    offboarding.cancelled_by = current_user.id
    offboarding.cancelled_at = datetime.utcnow()
    
    db.commit()
    db.refresh(offboarding)
    
    AuditService.log_cancel_offboarding(db, current_user.id, offboarding, previous_status)
    
    return offboarding
