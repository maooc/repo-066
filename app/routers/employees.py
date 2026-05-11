from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, require_roles
from app.models.models import User, Role, Employee
from app.schemas.schemas import EmployeeResponse, EmployeeDetail

router = APIRouter()


@router.get("/", response_model=List[EmployeeResponse])
async def list_employees(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR, Role.MANAGER, Role.AUDITOR))
):
    employees = db.query(Employee).offset(skip).limit(limit).all()
    return employees


@router.get("/{employee_id}", response_model=EmployeeDetail)
async def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Role.HR, Role.MANAGER, Role.AUDITOR))
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    return employee
