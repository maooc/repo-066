from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.models import (
    Role, OffboardingStatus, TaskType, TaskStatus
)


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None


class UserBase(BaseModel):
    username: str
    role: Role


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True


class EmployeeBase(BaseModel):
    name: str
    email: str
    department: str
    position: str
    employee_id: str


class EmployeeCreate(EmployeeBase):
    user_id: int


class EmployeeResponse(EmployeeBase):
    id: int
    user_id: int
    manager_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EmployeeDetail(EmployeeResponse):
    user: Optional[UserResponse] = None


class OffboardingRequestBase(BaseModel):
    employee_id: int
    last_workday: datetime
    reason: Optional[str] = None


class OffboardingRequestCreate(OffboardingRequestBase):
    pass


class OffboardingRequestResponse(BaseModel):
    id: int
    employee_id: int
    last_workday: datetime
    reason: Optional[str] = None
    status: OffboardingStatus
    initiated_by: int
    initiated_at: datetime
    closed_by: Optional[int] = None
    closed_at: Optional[datetime] = None
    cancelled_by: Optional[int] = None
    cancelled_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class HandoverTasksSummary(BaseModel):
    total_tasks: int = 0
    completed_tasks: int = 0
    pending_tasks: int = 0
    all_tasks_completed: bool = False

    class Config:
        from_attributes = True


class OffboardingRequestDetail(OffboardingRequestResponse):
    employee: Optional[EmployeeResponse] = None
    handover_tasks_summary: Optional[HandoverTasksSummary] = None


class HandoverTaskBase(BaseModel):
    offboarding_request_id: int
    task_type: TaskType
    assignee_role: Role


class HandoverTaskCreate(HandoverTaskBase):
    pass


class HandoverTaskResponse(BaseModel):
    id: int
    offboarding_request_id: int
    task_type: TaskType
    assignee_role: Role
    assignee_id: Optional[int] = None
    status: TaskStatus
    remarks: Optional[str] = None
    completed_by: Optional[int] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class HandoverTaskComplete(BaseModel):
    remarks: Optional[str] = None


class MockProviderLogResponse(BaseModel):
    id: int
    provider_name: str
    action: str
    employee_external_id: Optional[str] = None
    request_data: Optional[str] = None
    response_data: Optional[str] = None
    triggered_by: int
    triggered_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogResponse(BaseModel):
    id: int
    action: str
    table_name: Optional[str] = None
    record_id: Optional[int] = None
    old_values: Optional[str] = None
    new_values: Optional[str] = None
    user_id: int
    timestamp: datetime
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class OffboardingStatusUpdate(BaseModel):
    status: OffboardingStatus
