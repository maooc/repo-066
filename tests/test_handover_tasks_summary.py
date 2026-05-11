import pytest
from app.models.models import TaskStatus
from app.routers.offboardings import calculate_handover_tasks_summary


class MockHandoverTask:
    def __init__(self, status):
        self.status = status


class TestCalculateHandoverTasksSummary:
    
    def test_zero_tasks(self):
        tasks = []
        summary = calculate_handover_tasks_summary(tasks)
        
        assert summary.total_tasks == 0
        assert summary.completed_tasks == 0
        assert summary.pending_tasks == 0
        assert summary.all_tasks_completed == False
    
    def test_all_pending(self):
        tasks = [
            MockHandoverTask(TaskStatus.PENDING),
            MockHandoverTask(TaskStatus.PENDING),
            MockHandoverTask(TaskStatus.PENDING),
        ]
        summary = calculate_handover_tasks_summary(tasks)
        
        assert summary.total_tasks == 3
        assert summary.completed_tasks == 0
        assert summary.pending_tasks == 3
        assert summary.all_tasks_completed == False
    
    def test_all_completed(self):
        tasks = [
            MockHandoverTask(TaskStatus.COMPLETED),
            MockHandoverTask(TaskStatus.COMPLETED),
            MockHandoverTask(TaskStatus.COMPLETED),
        ]
        summary = calculate_handover_tasks_summary(tasks)
        
        assert summary.total_tasks == 3
        assert summary.completed_tasks == 3
        assert summary.pending_tasks == 0
        assert summary.all_tasks_completed == True
    
    def test_mixed_status(self):
        tasks = [
            MockHandoverTask(TaskStatus.COMPLETED),
            MockHandoverTask(TaskStatus.PENDING),
            MockHandoverTask(TaskStatus.COMPLETED),
        ]
        summary = calculate_handover_tasks_summary(tasks)
        
        assert summary.total_tasks == 3
        assert summary.completed_tasks == 2
        assert summary.pending_tasks == 1
        assert summary.all_tasks_completed == False
    
    def test_single_completed(self):
        tasks = [
            MockHandoverTask(TaskStatus.COMPLETED),
        ]
        summary = calculate_handover_tasks_summary(tasks)
        
        assert summary.total_tasks == 1
        assert summary.completed_tasks == 1
        assert summary.pending_tasks == 0
        assert summary.all_tasks_completed == True
    
    def test_single_pending(self):
        tasks = [
            MockHandoverTask(TaskStatus.PENDING),
        ]
        summary = calculate_handover_tasks_summary(tasks)
        
        assert summary.total_tasks == 1
        assert summary.completed_tasks == 0
        assert summary.pending_tasks == 1
        assert summary.all_tasks_completed == False
