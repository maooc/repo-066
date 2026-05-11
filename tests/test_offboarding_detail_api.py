import pytest
from app.models.models import TaskType, TaskStatus


class TestOffboardingDetailHandoverTasksSummary:
    
    def test_no_tasks_returns_zero_summary(
        self,
        test_client,
        auth_token_headers,
        create_offboarding_request
    ):
        offboarding = create_offboarding_request()
        
        response = test_client.get(
            f"/api/v1/offboardings/{offboarding.id}",
            headers=auth_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "handover_tasks_summary" in data
        summary = data["handover_tasks_summary"]
        
        assert summary["total_tasks"] == 0
        assert summary["completed_tasks"] == 0
        assert summary["pending_tasks"] == 0
        assert summary["all_tasks_completed"] == False
    
    def test_all_pending_tasks_returns_correct_summary(
        self,
        test_client,
        auth_token_headers,
        create_offboarding_request,
        create_handover_task
    ):
        offboarding = create_offboarding_request()
        
        create_handover_task(offboarding, TaskType.MANAGER_HANDOVER, TaskStatus.PENDING)
        create_handover_task(offboarding, TaskType.OFFICE_ASSET, TaskStatus.PENDING)
        create_handover_task(offboarding, TaskType.IT_PERMISSION, TaskStatus.PENDING)
        
        response = test_client.get(
            f"/api/v1/offboardings/{offboarding.id}",
            headers=auth_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "handover_tasks_summary" in data
        summary = data["handover_tasks_summary"]
        
        assert summary["total_tasks"] == 3
        assert summary["completed_tasks"] == 0
        assert summary["pending_tasks"] == 3
        assert summary["all_tasks_completed"] == False
    
    def test_all_completed_tasks_returns_correct_summary(
        self,
        test_client,
        auth_token_headers,
        create_offboarding_request,
        create_handover_task
    ):
        offboarding = create_offboarding_request()
        
        create_handover_task(offboarding, TaskType.MANAGER_HANDOVER, TaskStatus.COMPLETED)
        create_handover_task(offboarding, TaskType.OFFICE_ASSET, TaskStatus.COMPLETED)
        create_handover_task(offboarding, TaskType.IT_PERMISSION, TaskStatus.COMPLETED)
        
        response = test_client.get(
            f"/api/v1/offboardings/{offboarding.id}",
            headers=auth_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "handover_tasks_summary" in data
        summary = data["handover_tasks_summary"]
        
        assert summary["total_tasks"] == 3
        assert summary["completed_tasks"] == 3
        assert summary["pending_tasks"] == 0
        assert summary["all_tasks_completed"] == True
    
    def test_mixed_tasks_returns_correct_summary(
        self,
        test_client,
        auth_token_headers,
        create_offboarding_request,
        create_handover_task
    ):
        offboarding = create_offboarding_request()
        
        create_handover_task(offboarding, TaskType.MANAGER_HANDOVER, TaskStatus.COMPLETED)
        create_handover_task(offboarding, TaskType.OFFICE_ASSET, TaskStatus.PENDING)
        create_handover_task(offboarding, TaskType.IT_PERMISSION, TaskStatus.COMPLETED)
        
        response = test_client.get(
            f"/api/v1/offboardings/{offboarding.id}",
            headers=auth_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "handover_tasks_summary" in data
        summary = data["handover_tasks_summary"]
        
        assert summary["total_tasks"] == 3
        assert summary["completed_tasks"] == 2
        assert summary["pending_tasks"] == 1
        assert summary["all_tasks_completed"] == False
    
    def test_single_completed_task_returns_all_completed_true(
        self,
        test_client,
        auth_token_headers,
        create_offboarding_request,
        create_handover_task
    ):
        offboarding = create_offboarding_request()
        
        create_handover_task(offboarding, TaskType.MANAGER_HANDOVER, TaskStatus.COMPLETED)
        
        response = test_client.get(
            f"/api/v1/offboardings/{offboarding.id}",
            headers=auth_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "handover_tasks_summary" in data
        summary = data["handover_tasks_summary"]
        
        assert summary["total_tasks"] == 1
        assert summary["completed_tasks"] == 1
        assert summary["pending_tasks"] == 0
        assert summary["all_tasks_completed"] == True
    
    def test_single_pending_task_returns_all_completed_false(
        self,
        test_client,
        auth_token_headers,
        create_offboarding_request,
        create_handover_task
    ):
        offboarding = create_offboarding_request()
        
        create_handover_task(offboarding, TaskType.MANAGER_HANDOVER, TaskStatus.PENDING)
        
        response = test_client.get(
            f"/api/v1/offboardings/{offboarding.id}",
            headers=auth_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "handover_tasks_summary" in data
        summary = data["handover_tasks_summary"]
        
        assert summary["total_tasks"] == 1
        assert summary["completed_tasks"] == 0
        assert summary["pending_tasks"] == 1
        assert summary["all_tasks_completed"] == False
    
    def test_existing_fields_still_present_for_backward_compatibility(
        self,
        test_client,
        auth_token_headers,
        create_offboarding_request
    ):
        offboarding = create_offboarding_request()
        
        response = test_client.get(
            f"/api/v1/offboardings/{offboarding.id}",
            headers=auth_token_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "id" in data
        assert "employee_id" in data
        assert "last_workday" in data
        assert "reason" in data
        assert "status" in data
        assert "initiated_by" in data
        assert "initiated_at" in data
        assert "created_at" in data
        assert "updated_at" in data
        assert "employee" in data
