import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, DateTime, Text, ForeignKey
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class Role(str, enum.Enum):
    HR = "hr"
    MANAGER = "manager"
    ADMIN_IT = "admin_it"
    ADMIN_OFFICE = "admin_office"
    AUDITOR = "auditor"


class OffboardingStatus(str, enum.Enum):
    DRAFT = "draft"
    HANDOVER = "handover"
    READY_TO_CLOSE = "ready_to_close"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class TaskType(str, enum.Enum):
    MANAGER_HANDOVER = "manager_handover"
    OFFICE_ASSET = "office_asset"
    IT_PERMISSION = "it_permission"


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    employee = relationship(
        "Employee", 
        back_populates="user", 
        uselist=False,
        foreign_keys="[Employee.user_id]"
    )


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    department = Column(String(100), nullable=False)
    position = Column(String(100), nullable=False)
    employee_id = Column(String(50), unique=True, index=True, nullable=False)
    manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="employee", foreign_keys=[user_id])
    manager = relationship("User", foreign_keys=[manager_id])
    offboarding_requests = relationship("OffboardingRequest", back_populates="employee")


class OffboardingRequest(Base):
    __tablename__ = "offboarding_requests"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    last_workday = Column(DateTime, nullable=False)
    reason = Column(Text, nullable=True)
    status = Column(String(20), default=OffboardingStatus.DRAFT.value)
    initiated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    initiated_at = Column(DateTime, default=datetime.utcnow)
    closed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    closed_at = Column(DateTime, nullable=True)
    cancelled_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    employee = relationship("Employee", back_populates="offboarding_requests")
    handover_tasks = relationship("HandoverTask", back_populates="offboarding_request")


class HandoverTask(Base):
    __tablename__ = "handover_tasks"

    id = Column(Integer, primary_key=True, index=True)
    offboarding_request_id = Column(Integer, ForeignKey("offboarding_requests.id"), nullable=False)
    task_type = Column(String(30), nullable=False)
    assignee_role = Column(String(20), nullable=False)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(String(20), default=TaskStatus.PENDING.value)
    remarks = Column(Text, nullable=True)
    completed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    offboarding_request = relationship("OffboardingRequest", back_populates="handover_tasks")
    assignee = relationship("User", foreign_keys=[assignee_id])


class MockProviderLog(Base):
    __tablename__ = "mock_provider_logs"

    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(100), nullable=False)
    action = Column(String(100), nullable=False)
    employee_external_id = Column(String(100), nullable=True)
    request_data = Column(Text, nullable=True)
    response_data = Column(Text, nullable=True)
    triggered_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    triggered_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)
    table_name = Column(String(100), nullable=True)
    record_id = Column(Integer, nullable=True)
    old_values = Column(Text, nullable=True)
    new_values = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)