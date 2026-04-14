"""Smoke tests for core API availability."""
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


def test_root_endpoint(monkeypatch):
    monkeypatch.setattr(ollama_client, "check_health", _healthy)
    monkeypatch.setattr(ollama_client, "list_models", _models)
    monkeypatch.setattr(ollama_client, "close", _close)

    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "running"
    assert payload["message"] == "Course Automation Platform API"


def test_health_endpoint(monkeypatch):
    monkeypatch.setattr(ollama_client, "check_health", _healthy)
    monkeypatch.setattr(ollama_client, "list_models", _models)
    monkeypatch.setattr(ollama_client, "close", _close)

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"
    assert payload["database"] == "connected"
    assert payload["ollama"] in {"connected", "disconnected"}
