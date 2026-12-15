from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from backend.app import db
from backend.app import main
from backend.app.routes import chat as chat_routes


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_DIR", tmp_path)
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis-test.db")
    db.init_db()
    monkeypatch.setattr(main, "GEMINI_API_KEY", "")
    monkeypatch.setattr(main, "OPENAI_API_KEY", "")
    monkeypatch.setattr(chat_routes, "GEMINI_API_KEY", "")
    monkeypatch.setattr(chat_routes, "OPENAI_API_KEY", "")
    return TestClient(main.app)


def register(client: TestClient, email: str = "jarvis@example.com") -> str:
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "StrongPass123"},
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def test_health_reports_backend_and_missing_ai_provider(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "jarvis-backend",
        "ai_configured": False,
        "ai_provider": "none",
        "ai_model": "",
    }


def test_health_prefers_gemini_without_exposing_key(client, monkeypatch):
    monkeypatch.setattr(main, "GEMINI_API_KEY", "secret-test-key")
    monkeypatch.setattr(main, "GEMINI_MODEL", "gemini-test")
    monkeypatch.setattr(main, "OPENAI_API_KEY", "fallback-test-key")

    data = client.get("/health").json()

    assert data["ai_configured"] is True
    assert data["ai_provider"] == "gemini"
    assert data["ai_model"] == "gemini-test"
    assert "secret-test-key" not in str(data)
    assert "fallback-test-key" not in str(data)


def test_register_login_and_logout(client):
    token = register(client)
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "jarvis@example.com"

    login = client.post(
        "/api/auth/login",
        json={"email": "JARVIS@example.com", "password": "StrongPass123"},
    )
    assert login.status_code == 200

    logout = client.post("/api/auth/logout", headers=headers)
    assert logout.status_code == 200
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_chat_history_tasks_and_memory_are_saved_per_user(client):
    token = register(client)
    headers = {"Authorization": f"Bearer {token}"}

    session_response = client.post("/api/sessions", headers=headers)
    assert session_response.status_code == 201
    session_id = session_response.json()["session"]["id"]

    chat = client.post(
        f"/api/chat?session_id={session_id}",
        headers=headers,
        json={"message": "أهلا يا جارفيس"},
    )
    assert chat.status_code == 200
    assert "محرك الذكاء الاصطناعي غير مفعّل" in chat.json()["reply"]

    history = client.get(
        f"/api/chat/history?session_id={session_id}",
        headers=headers,
    )
    assert history.status_code == 200
    assert [item["role"] for item in history.json()["messages"]] == ["user", "assistant"]

    task = client.post(
        f"/api/tasks?session_id={session_id}",
        headers=headers,
        json={"title": "مراجعة الكيمياء"},
    )
    assert task.status_code == 201
    task_id = task.json()["task"]["id"]

    completed = client.patch(
        f"/api/tasks/{task_id}?session_id={session_id}",
        headers=headers,
        json={"completed": True},
    )
    assert completed.status_code == 200
    assert completed.json()["task"]["completed"] is True

    memory = client.post(
        "/api/memories",
        headers=headers,
        json={"content": "أفضل الشرح باللغة العربية المصرية"},
    )
    assert memory.status_code == 201
    memory_id = memory.json()["memory"]["id"]

    listed = client.get("/api/memories", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["memories"][0]["content"] == "أفضل الشرح باللغة العربية المصرية"

    deleted = client.delete(f"/api/memories/{memory_id}", headers=headers)
    assert deleted.status_code == 204


def test_private_endpoints_reject_missing_authentication(client):
    assert client.get("/api/sessions").status_code == 401
    assert client.post("/api/sessions").status_code == 401

def test_cors_allows_local_frontend(client):
    response = client.options(
        "/api/sessions",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_gemini_provider_builds_request_and_joins_response_parts(monkeypatch):
    captured = {}

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def read(self):
            return json.dumps({
                "candidates": [{
                    "content": {
                        "parts": [{"text": "أهلًا"}, {"text": "بك"}]
                    }
                }]
            }).encode("utf-8")

    def fake_urlopen(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return FakeResponse()

    monkeypatch.setattr(chat_routes, "GEMINI_API_KEY", "unit-test-key")
    monkeypatch.setattr(chat_routes, "GEMINI_MODEL", "gemini-test")
    monkeypatch.setattr(chat_routes, "urlopen", fake_urlopen)

    reply = chat_routes.generate_gemini_reply(
        "أنت مساعد مفيد",
        [
            {"role": "user", "content": "السؤال السابق"},
            {"role": "assistant", "content": "الإجابة السابقة"},
        ],
        "السؤال الحالي",
    )

    assert reply == "أهلًا\nبك"
    assert captured["timeout"] == 35
    assert captured["request"].full_url.endswith("/models/gemini-test:generateContent")
    assert captured["request"].get_header("X-goog-api-key") == "unit-test-key"
    assert captured["payload"]["systemInstruction"]["parts"][0]["text"] == "أنت مساعد مفيد"
    assert [item["role"] for item in captured["payload"]["contents"]] == [
        "user", "model", "user"
    ]
    assert captured["payload"]["contents"][-1]["parts"][0]["text"] == "السؤال الحالي"
