"""
tests/test_models.py
---------------------
Unit tests for app/models/task.py (Task, Project dataclasses).

These tests exercise validation and computed properties only —
no database, no UI.
"""

from datetime import date, timedelta

import pytest

from app.models.task import Task, Project, TaskStatus, TaskPriority


# ---------------------------------------------------------------------------
# Project
# ---------------------------------------------------------------------------
class TestProject:
    def test_creates_with_valid_name(self):
        project = Project(name="Website Redesign", description="Q3 initiative")
        assert project.name == "Website Redesign"
        assert project.id is None

    def test_rejects_empty_name(self):
        with pytest.raises(ValueError):
            Project(name="")

    def test_rejects_whitespace_only_name(self):
        with pytest.raises(ValueError):
            Project(name="   ")

    def test_to_dict_excludes_id(self):
        project = Project(name="Test", description="desc")
        data = project.to_dict()
        assert "id" not in data
        assert data["name"] == "Test"
        assert data["description"] == "desc"
        assert "created_at" in data


# ---------------------------------------------------------------------------
# Task
# ---------------------------------------------------------------------------
class TestTask:
    def test_creates_with_valid_title(self):
        task = Task(title="Write tests")
        assert task.title == "Write tests"
        assert task.status == TaskStatus.TODO
        assert task.priority == TaskPriority.MEDIUM

    def test_rejects_empty_title(self):
        with pytest.raises(ValueError):
            Task(title="")

    def test_rejects_whitespace_only_title(self):
        with pytest.raises(ValueError):
            Task(title="   ")

    def test_is_done_reflects_status(self):
        task = Task(title="Ship feature", status=TaskStatus.DONE)
        assert task.is_done is True

        task2 = Task(title="Plan feature", status=TaskStatus.TODO)
        assert task2.is_done is False

    def test_mark_done_updates_status(self):
        task = Task(title="Finish report")
        task.mark_done()
        assert task.status == TaskStatus.DONE
        assert task.is_done is True

    def test_mark_in_progress_updates_status(self):
        task = Task(title="Start report")
        task.mark_in_progress()
        assert task.status == TaskStatus.IN_PROGRESS

    def test_is_overdue_true_for_past_due_date_and_not_done(self):
        yesterday = date.today() - timedelta(days=1)
        task = Task(title="Late task", due_date=yesterday, status=TaskStatus.TODO)
        assert task.is_overdue is True

    def test_is_overdue_false_when_done_even_if_past_due(self):
        yesterday = date.today() - timedelta(days=1)
        task = Task(title="Late but finished", due_date=yesterday, status=TaskStatus.DONE)
        assert task.is_overdue is False

    def test_is_overdue_false_when_no_due_date(self):
        task = Task(title="No deadline")
        assert task.is_overdue is False

    def test_is_overdue_false_for_future_due_date(self):
        tomorrow = date.today() + timedelta(days=1)
        task = Task(title="Upcoming", due_date=tomorrow)
        assert task.is_overdue is False

    def test_to_dict_excludes_id_and_serializes_enums(self):
        task = Task(
            title="Serialize me",
            priority=TaskPriority.HIGH,
            status=TaskStatus.IN_PROGRESS,
            due_date=date(2026, 1, 1),
        )
        data = task.to_dict()
        assert "id" not in data
        assert data["priority"] == "high"
        assert data["status"] == "in_progress"
        assert data["due_date"] == "2026-01-01"

    def test_to_dict_handles_none_due_date(self):
        task = Task(title="No date")
        data = task.to_dict()
        assert data["due_date"] is None
        