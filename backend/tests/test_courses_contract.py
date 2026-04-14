"""Contract tests for core course APIs."""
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


async def _generate_stub(*args, **kwargs):
    return {
        "success": True,
        "model_used": "llama3.2:3b",
        "response": "Module 1: Intro\nModule 2: Practice",
        "total_duration": 1,
    }


def _prepare_user() -> int:
    db = SessionLocal()
    try:
        tag = uuid.uuid4().hex[:8]
        user = User(
            email=f"contract-{tag}@demo.local",
            username=f"contract_{tag}",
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


def _client(monkeypatch) -> TestClient:
    monkeypatch.setattr(ollama_client, "check_health", _healthy)
    monkeypatch.setattr(ollama_client, "list_models", _models)
    monkeypatch.setattr(ollama_client, "close", _close)
    monkeypatch.setattr(ollama_client, "generate", _generate_stub)
    return TestClient(app)


def test_course_create_list_and_fetch(monkeypatch):
    instructor_id = _prepare_user()

    with _client(monkeypatch) as client:
        create_response = client.post(
            "/api/courses/",
            json={
                "title": "Contract Test Course",
                "description": "Course API contract validation",
                "instructor_id": instructor_id,
                "difficulty_level": "beginner",
                "estimated_duration_hours": 8,
            },
        )

        assert create_response.status_code == 201
        created = create_response.json()
        assert created["title"] == "Contract Test Course"
        assert created["skill_level"] == "beginner"

        list_response = client.get("/api/courses")
        assert list_response.status_code == 200
        listed = list_response.json()
        assert any(course["id"] == created["id"] for course in listed)

        get_response = client.get(f"/api/courses/{created['id']}")
        assert get_response.status_code == 200
        fetched = get_response.json()
        assert fetched["id"] == created["id"]


def test_module_and_learning_unit_contract(monkeypatch):
    instructor_id = _prepare_user()

    with _client(monkeypatch) as client:
        course = client.post(
            "/api/courses/",
            json={
                "title": "Contract Module Course",
                "description": "Module and unit contract validation",
                "instructor_id": instructor_id,
            },
        ).json()

        module_response = client.post(
            "/api/courses/modules",
            json={
                "course_id": course["id"],
                "title": "Module A",
                "description": "Module description",
                "sequence_order": 1,
                "duration_hours": 2,
            },
        )
        assert module_response.status_code == 201
        module = module_response.json()
        assert module["course_id"] == course["id"]

        unit_response = client.post(
            "/api/courses/learning-units",
            json={
                "module_id": module["id"],
                "title": "Unit A",
                "objectives": ["Understand basics", "Apply basics"],
                "sequence_order": 1,
                "difficulty_level": "intermediate",
                "duration_minutes": 45,
            },
        )
        assert unit_response.status_code == 201
        unit = unit_response.json()
        assert unit["module_id"] == module["id"]

        unit_list_response = client.get(f"/api/courses/modules/{module['id']}/learning-units")
        assert unit_list_response.status_code == 200
        units = unit_list_response.json()
        assert any(item["id"] == unit["id"] for item in units)


def test_outline_generation_contract(monkeypatch):
    instructor_id = _prepare_user()

    with _client(monkeypatch) as client:
        course = client.post(
            "/api/courses/",
            json={
                "title": "Outline Contract Course",
                "description": "Outline generation contract validation",
                "instructor_id": instructor_id,
            },
        ).json()

        outline_response = client.post(f"/api/courses/{course['id']}/outline?num_modules=2")
        assert outline_response.status_code == 200

        payload = outline_response.json()
        assert payload["course_id"] == course["id"]
        assert "outline" in payload
        assert "model_used" in payload
