"""Smoke tests for newly added API routes."""
import os
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app
from app.llm.ollama_client import ollama_client


async def _healthy() -> bool:
    return True


async def _models() -> list[str]:
    return ["llama3.2:3b"]


async def _close() -> None:
    return None


def _client(monkeypatch) -> TestClient:
    monkeypatch.setattr(ollama_client, "check_health", _healthy)
    monkeypatch.setattr(ollama_client, "list_models", _models)
    monkeypatch.setattr(ollama_client, "close", _close)
    return TestClient(app)


def test_analytics_route_available(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.get("/api/analytics/course/1")

    assert response.status_code == 200


def test_adaptive_route_available(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.get("/api/adaptive/path/1/1")

    # No seeded learner profile by default, but route should exist.
    assert response.status_code == 404


def test_mindmap_route_available(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.post(
            "/api/mindmaps/generate",
            json={"learning_unit_id": 9999, "depth": 3, "style": "hierarchical"},
        )

    assert response.status_code == 404


def test_mentor_script_route_available(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.post(
            "/api/mentor-scripts/generate",
            json={"lesson_id": 9999, "include_activities": True},
        )

    assert response.status_code == 404


def test_localization_languages_route_available(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.get("/api/localization/languages")

    assert response.status_code == 200


def test_blooms_classify_route_available(monkeypatch):
    async def _generate_stub(*args, **kwargs):
        return {
            "success": True,
            "model_used": "llama3.2:3b",
            "response": "Level: apply\nConfidence: 70\nJustification: Action-oriented objective\nSuggested Improvement: Apply concept in practical settings.",
        }

    monkeypatch.setattr(ollama_client, "generate", _generate_stub)
    with _client(monkeypatch) as client:
        response = client.post(
            "/api/blooms/classify",
            json={"objective": "Apply sorting algorithm to optimize performance", "context": "programming"},
        )

    assert response.status_code == 200
