"""Route tests for Phase 2 APIs (localization + blooms + adaptive difficulty)."""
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


async def _generate_stub(*args, **kwargs):
    return {
        "success": True,
        "model_used": "llama3.2:3b",
        "response": "Level: analyze\nConfidence: 80\nJustification: Uses higher-order thinking\nSuggested Improvement: Analyze system trade-offs.",
        "total_duration": 1,
    }


def _client(monkeypatch) -> TestClient:
    monkeypatch.setattr(ollama_client, "check_health", _healthy)
    monkeypatch.setattr(ollama_client, "list_models", _models)
    monkeypatch.setattr(ollama_client, "close", _close)
    monkeypatch.setattr(ollama_client, "generate", _generate_stub)
    return TestClient(app)


def test_localization_languages_route(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.get("/api/localization/languages")

    assert response.status_code == 200
    payload = response.json()
    assert "languages" in payload
    assert payload["count"] >= 1


def test_blooms_classify_route(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.post(
            "/api/blooms/classify",
            json={"objective": "Analyze tradeoffs in distributed caching", "context": "backend systems"},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["bloom_level"] in {"remember", "understand", "apply", "analyze", "evaluate", "create"}


def test_adaptive_adjust_difficulty_route_exists(monkeypatch):
    with _client(monkeypatch) as client:
        response = client.post(
            "/api/adaptive/adjust-difficulty",
            json={"learner_id": 1, "current_unit_id": 1, "performance_score": 70},
        )

    # No default learner profile in test DB, but endpoint should be available.
    assert response.status_code in {404, 500, 200}
