"""
tests/test_task_service.py
----------------------------
Unit tests for app/services/task_service.py (TaskService, ProjectService).

Uses a fresh in-memory SQLite database per test via pytest fixtures —
exercises real SQL, not mocks.
"""

import pytest

from app.database.database import Database
from app.services.task_service import TaskService, ProjectService
from app.models.task import Task, Project, TaskStatus, TaskPriority


@pytest.fixture
def db():
    database = Database(":memory:")
    database.connect()
    yield database
    database.close()


@pytest.fixture
def task_service(db):
    # tasks.project_id has a FOREIGN KEY to projects(id); SQLite enforces
    # this at INSERT time (foreign_keys=ON), so the projects table must
    # exist first — mirrors the init order in main.py.
    ProjectService(db)
    return TaskService(db)


@pytest.fixture
def project_service(db):
    return ProjectService(db)


# ---------------------------------------------------------------------------
# TaskService
# ---------------------------------------------------------------------------
class TestTaskService:
    def test_create_assigns_id(self, task_service):
        task = task_service.create(Task(title="Write docs"))
        assert task.id is not None

    def test_get_all_returns_created_tasks(self, task_service):
        task_service.create(Task(title="Task A"))
        task_service.create(Task(title="Task B"))
        tasks = task_service.get_all()
        assert len(tasks) == 2
        assert {t.title for t in tasks} == {"Task A", "Task B"}

    def test_get_by_id_returns_correct_task(self, task_service):
        created = task_service.create(Task(title="Find me"))
        fetched = task_service.get_by_id(created.id)
        assert fetched is not None
        assert fetched.title == "Find me"

    def test_get_by_id_returns_none_when_missing(self, task_service):
        assert task_service.get_by_id(999) is None

    def test_update_persists_changes(self, task_service):
        task = task_service.create(Task(title="Original"))
        task.title = "Updated"
        task_service.update(task)
        fetched = task_service.get_by_id(task.id)
        assert fetched.title == "Updated"

    def test_update_without_id_raises(self, task_service):
        task = Task(title="No id")
        with pytest.raises(ValueError):
            task_service.update(task)

    def test_delete_removes_task(self, task_service):
        task = task_service.create(Task(title="Temporary"))
        task_service.delete(task.id)
        assert task_service.get_by_id(task.id) is None

    def test_set_status_updates_status(self, task_service):
        task = task_service.create(Task(title="In progress soon"))
        task_service.set_status(task.id, TaskStatus.IN_PROGRESS)
        fetched = task_service.get_by_id(task.id)
        assert fetched.status == TaskStatus.IN_PROGRESS

    def test_get_by_status_filters_correctly(self, task_service):
        t1 = task_service.create(Task(title="Todo task"))
        t2 = task_service.create(Task(title="Done task"))
        task_service.set_status(t2.id, TaskStatus.DONE)

        todo_tasks = task_service.get_by_status(TaskStatus.TODO)
        done_tasks = task_service.get_by_status(TaskStatus.DONE)

        assert [t.id for t in todo_tasks] == [t1.id]
        assert [t.id for t in done_tasks] == [t2.id]

    def test_get_counts_reflects_status_distribution(self, task_service):
        a = task_service.create(Task(title="A"))
        b = task_service.create(Task(title="B"))
        c = task_service.create(Task(title="C"))
        task_service.set_status(b.id, TaskStatus.IN_PROGRESS)
        task_service.set_status(c.id, TaskStatus.DONE)

        counts = task_service.get_counts()
        assert counts == {"total": 3, "active": 1, "pending": 1, "archived": 1}

    def test_delete_all_removes_every_task(self, task_service):
        task_service.create(Task(title="A"))
        task_service.create(Task(title="B"))
        task_service.delete_all()
        assert task_service.get_all() == []


# ---------------------------------------------------------------------------
# ProjectService
# ---------------------------------------------------------------------------
class TestProjectService:
    def test_create_assigns_id(self, project_service):
        project = project_service.create(Project(name="Website"))
        assert project.id is not None

    def test_get_by_project_returns_only_matching_tasks(self, task_service, project_service):
        project = project_service.create(Project(name="Website"))
        other_project = project_service.create(Project(name="Mobile App"))

        task_service.create(Task(title="Homepage", project_id=project.id))
        task_service.create(Task(title="Onboarding", project_id=other_project.id))

        website_tasks = task_service.get_by_project(project.id)
        assert len(website_tasks) == 1
        assert website_tasks[0].title == "Homepage"

    def test_delete_blocked_when_tasks_remain(self, task_service, project_service):
        project = project_service.create(Project(name="Has tasks"))
        task_service.create(Task(title="Blocking task", project_id=project.id))

        with pytest.raises(ValueError):
            project_service.delete(project.id, task_service)

    def test_delete_succeeds_when_no_tasks_remain(self, task_service, project_service):
        project = project_service.create(Project(name="Empty project"))
        project_service.delete(project.id, task_service)
        assert project_service.get_by_id(project.id) is None

    def test_delete_all_removes_every_project(self, project_service):
        project_service.create(Project(name="A"))
        project_service.create(Project(name="B"))
        project_service.delete_all()
        assert project_service.get_all() == []