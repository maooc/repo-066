import json
from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.models import (
    OffboardingRequest, HandoverTask, OffboardingStatus, TaskStatus,
    MockProviderLog, AuditLog, Role
)


class StateMachineError(Exception):
    pass


class OffboardingStateMachine:
    ALLOWED_TRANSITIONS = {
        OffboardingStatus.DRAFT: [OffboardingStatus.HANDOVER, OffboardingStatus.CANCELLED],
        OffboardingStatus.HANDOVER: [OffboardingStatus.READY_TO_CLOSE, OffboardingStatus.CANCELLED],
        OffboardingStatus.READY_TO_CLOSE: [OffboardingStatus.CLOSED, OffboardingStatus.CANCELLED],
        OffboardingStatus.CLOSED: [],
        OffboardingStatus.CANCELLED: [],
    }

    @classmethod
    def can_transition(
        cls, current_status: OffboardingStatus, target_status: OffboardingStatus
    ) -> bool:
        allowed = cls.ALLOWED_TRANSITIONS.get(current_status, [])
        return target_status in allowed

    @classmethod
    def validate_transition(
        cls, current_status: OffboardingStatus, target_status: OffboardingStatus
    ) -> None:
        if not cls.can_transition(current_status, target_status):
            raise StateMachineError(
                f"不允许从 {current_status.value} 转换到 {target_status.value}"
            )

    @classmethod
    def check_ready_to_close(cls, tasks: List[HandoverTask]) -> bool:
        if not tasks:
            return False
        return all(task.status == TaskStatus.COMPLETED for task in tasks)


class MockAccountProvider:
    PROVIDER_NAME = "MockAccountProvider"

    @classmethod
    def revoke(
        cls,
        db: Session,
        employee_id: int,
        employee_external_id: str,
        triggered_by: int
    ) -> MockProviderLog:
        request_data = json.dumps({
            "action": "revoke",
            "employee_id": employee_id,
            "employee_external_id": employee_external_id
        })
        
        response_data = json.dumps({
            "status": "success",
            "message": f"Mock: 已成功回收员工 {employee_external_id} 的所有账号权限",
            "timestamp": datetime.utcnow().isoformat()
        })

        log = MockProviderLog(
            provider_name=cls.PROVIDER_NAME,
            action="revoke",
            employee_external_id=employee_external_id,
            request_data=request_data,
            response_data=response_data,
            triggered_by=triggered_by
        )
        
        db.add(log)
        db.commit()
        db.refresh(log)
        
        return log

    @classmethod
    def send_reminder(
        cls,
        db: Session,
        employee_id: int,
        employee_external_id: str,
        reminder_type: str,
        triggered_by: int
    ) -> MockProviderLog:
        request_data = json.dumps({
            "action": "send_reminder",
            "employee_id": employee_id,
            "employee_external_id": employee_external_id,
            "reminder_type": reminder_type
        })
        
        response_data = json.dumps({
            "status": "success",
            "message": f"Mock: 已成功发送 {reminder_type} 提醒给员工 {employee_external_id}",
            "timestamp": datetime.utcnow().isoformat()
        })

        log = MockProviderLog(
            provider_name=cls.PROVIDER_NAME,
            action=f"send_reminder:{reminder_type}",
            employee_external_id=employee_external_id,
            request_data=request_data,
            response_data=response_data,
            triggered_by=triggered_by
        )
        
        db.add(log)
        db.commit()
        db.refresh(log)
        
        return log


class AuditService:
    @staticmethod
    def log(
        db: Session,
        action: str,
        user_id: int,
        table_name: Optional[str] = None,
        record_id: Optional[int] = None,
        old_values: Optional[dict] = None,
        new_values: Optional[dict] = None,
        description: Optional[str] = None
    ) -> AuditLog:
        audit_log = AuditLog(
            action=action,
            table_name=table_name,
            record_id=record_id,
            old_values=json.dumps(old_values) if old_values else None,
            new_values=json.dumps(new_values) if new_values else None,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            description=description
        )
        
        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)
        
        return audit_log

    @staticmethod
    def log_initiate_offboarding(
        db: Session,
        user_id: int,
        offboarding_request: OffboardingRequest
    ) -> AuditLog:
        return AuditService.log(
            db=db,
            action="initiate_offboarding",
            user_id=user_id,
            table_name="offboarding_requests",
            record_id=offboarding_request.id,
            new_values={
                "employee_id": offboarding_request.employee_id,
                "last_workday": offboarding_request.last_workday.isoformat() if offboarding_request.last_workday else None,
                "status": offboarding_request.status.value
            },
            description=f"HR 发起了离职申请，员工ID: {offboarding_request.employee_id}"
        )

    @staticmethod
    def log_complete_task(
        db: Session,
        user_id: int,
        task: HandoverTask
    ) -> AuditLog:
        return AuditService.log(
            db=db,
            action="complete_task",
            user_id=user_id,
            table_name="handover_tasks",
            record_id=task.id,
            old_values={"status": TaskStatus.PENDING.value},
            new_values={"status": TaskStatus.COMPLETED.value},
            description=f"完成交接任务: {task.task_type.value}"
        )

    @staticmethod
    def log_close_offboarding(
        db: Session,
        user_id: int,
        offboarding_request: OffboardingRequest
    ) -> AuditLog:
        return AuditService.log(
            db=db,
            action="close_offboarding",
            user_id=user_id,
            table_name="offboarding_requests",
            record_id=offboarding_request.id,
            old_values={"status": OffboardingStatus.READY_TO_CLOSE.value},
            new_values={"status": OffboardingStatus.CLOSED.value},
            description=f"HR 结案，离职申请ID: {offboarding_request.id}"
        )

    @staticmethod
    def log_cancel_offboarding(
        db: Session,
        user_id: int,
        offboarding_request: OffboardingRequest,
        previous_status: OffboardingStatus
    ) -> AuditLog:
        return AuditService.log(
            db=db,
            action="cancel_offboarding",
            user_id=user_id,
            table_name="offboarding_requests",
            record_id=offboarding_request.id,
            old_values={"status": previous_status.value},
            new_values={"status": OffboardingStatus.CANCELLED.value},
            description=f"撤销离职申请，申请ID: {offboarding_request.id}"
        )
