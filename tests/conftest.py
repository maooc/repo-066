import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import get_password_hash, create_access_token
from app.models.models import (
    User, Employee, Role, OffboardingRequest, OffboardingStatus,
    HandoverTask, TaskType, TaskStatus
)
from app.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_client():
    with TestClient(app) as client:
        yield client


@pytest.fixture(scope="function")
def test_hr_user(db_session):
    user = User(
        username="test_hr",
        hashed_password=get_password_hash("test123456"),
        role=Role.HR
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    employee = Employee(
        user_id=user.id,
        name="测试HR",
        email="hr@test.com",
        department="人力资源部",
        position="HR专员",
        employee_id="HR001"
    )
    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)
    
    return user


@pytest.fixture(scope="function")
def test_manager_user(db_session):
    user = User(
        username="test_manager",
        hashed_password=get_password_hash("test123456"),
        role=Role.MANAGER
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    employee = Employee(
        user_id=user.id,
        name="测试主管",
        email="manager@test.com",
        department="技术部",
        position="部门经理",
        employee_id="MGR001"
    )
    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)
    
    return user


@pytest.fixture(scope="function")
def test_employee(db_session, test_manager_user):
    user = User(
        username="test_employee",
        hashed_password=get_password_hash("test123456"),
        role=Role.MANAGER
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    employee = Employee(
        user_id=user.id,
        name="测试员工",
        email="employee@test.com",
        department="技术部",
        position="开发工程师",
        employee_id="EMP001",
        manager_id=test_manager_user.id
    )
    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)
    
    return employee


@pytest.fixture(scope="function")
def auth_token_headers(test_hr_user):
    token = create_access_token(subject=test_hr_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="function")
def create_offboarding_request(db_session, test_employee, test_hr_user):
    def _create_offboarding(status=OffboardingStatus.HANDOVER):
        offboarding = OffboardingRequest(
            employee_id=test_employee.id,
            last_workday=datetime.utcnow() + timedelta(days=30),
            reason="测试离职原因",
            status=status,
            initiated_by=test_hr_user.id
        )
        db_session.add(offboarding)
        db_session.commit()
        db_session.refresh(offboarding)
        return offboarding
    return _create_offboarding


@pytest.fixture(scope="function")
def create_handover_task(db_session):
    def _create_task(offboarding_request, task_type, status=TaskStatus.PENDING, assignee_role=Role.MANAGER):
        task = HandoverTask(
            offboarding_request_id=offboarding_request.id,
            task_type=task_type,
            assignee_role=assignee_role,
            status=status
        )
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)
        return task
    return _create_task
