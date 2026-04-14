"""End-to-end style API smoke for core authoring workflow."""
import os
import sys
import uuid

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app
from app.llm.ollama_client import ollama_client
from app.database import SessionLocal
from app.models import User, UserRole


async def _healthy() -> bool:
    return True


async def _models() -> list[str]:
    return ["llama3.2:3b"]


async def _close() -> None:
    return None


def _prepare_user() -> int:
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(
            email=f"e2e-{tag}@demo.local",
            username=f"e2e_{tag}",
            hashed_password="dev-only-password",
            role=UserRole.INSTRUCTOR,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user.id
    finally:
        db.close()


def test_authoring_flow_smoke(monkeypatch):
    monkeypatch.setattr(ollama_client, "check_health", _healthy)
    monkeypatch.setattr(ollama_client, "list_models", _models)
    monkeypatch.setattr(ollama_client, "close", _close)

    instructor_id = _prepare_user()

    with TestClient(app) as client:
        course = client.post(
            "/api/courses/",
            json={
                "title": "E2E Flow Course",
                "description": "Workflow smoke",
                "instructor_id": instructor_id,
                "difficulty_level": "intermediate",
                "estimated_duration_hours": 6,
            },
        )
        assert course.status_code == 201
        course_payload = course.json()

        module = client.post(
            "/api/courses/modules",
            json={
                "course_id": course_payload["id"],
                "title": "Module One",
                "description": "Module desc",
                "sequence_order": 1,
                "duration_hours": 2,
            },
        )
        assert module.status_code == 201
        module_payload = module.json()

        unit = client.post(
            "/api/courses/learning-units",
            json={
                "module_id": module_payload["id"],
                "title": "Unit One",
                "objectives": ["Apply concept", "Analyze outcome"],
                "sequence_order": 1,
            },
        )
        assert unit.status_code == 201

        list_modules = client.get(f"/api/courses/{course_payload['id']}/modules")
        assert list_modules.status_code == 200
        assert len(list_modules.json()) >= 1
