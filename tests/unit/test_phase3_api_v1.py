"""Phase 3 — /api/v1 gateway surface tests."""

from __future__ import annotations


def test_v1_router_mounted():
    from interfaces.api.main import app

    # Newer FastAPI releases represent included routers as nested routes.
    assert "get" in app.openapi()["paths"]["/api/v1/health"]


def test_v1_index_and_health_via_testclient():
    try:
        from fastapi.testclient import TestClient
    except Exception:
        return  # optional if starlette test client missing

    from interfaces.api.main import app

    client = TestClient(app)
    r = client.get("/api/v1/")
    assert r.status_code == 200
    data = r.json()
    assert data.get("prefix") == "/api/v1"
    assert "endpoints" in data

    h = client.get("/api/v1/health")
    assert h.status_code == 200
    body = h.json()
    assert "ok" in body or "components" in body


def test_legacy_routes_still_present():
    from interfaces.api.main import app

    paths = {getattr(r, "path", None) for r in app.routes}
    assert "/health" in paths
    assert "/think" in paths
    assert "/reason" in paths


def test_task_store_roundtrip():
    from interfaces.api.v1.tasks_store import TaskStore

    store = TaskStore()
    t = store.create("demo", goal="g", action="reason")
    assert t.id.startswith("TK-")
    got = store.get(t.id)
    assert got is not None
    assert got.title == "demo"
    listed = store.list()
    assert any(x.id == t.id for x in listed)


def test_v1_tasks_http():
    try:
        from fastapi.testclient import TestClient
    except Exception:
        return

    from interfaces.api.main import app

    client = TestClient(app)
    created = client.post(
        "/api/v1/tasks",
        json={"title": "phase3-test", "goal": "check", "action": "reason"},
    )
    assert created.status_code == 200
    tid = created.json()["task"]["id"]
    got = client.get(f"/api/v1/tasks/{tid}")
    assert got.status_code == 200
    assert got.json()["task"]["title"] == "phase3-test"
    listed = client.get("/api/v1/tasks")
    assert listed.status_code == 200
    assert created.json()["durable"] is True
    assert listed.json()["durable"] is True
    assert any(task["id"] == tid for task in listed.json()["tasks"])


def test_v1_tools_accept_arguments_but_reject_permission_overrides():
    from fastapi.testclient import TestClient

    from interfaces.api.main import app

    client = TestClient(app)
    url = "/api/v1/tools/call"
    result = client.post(url, json={"name": "echo", "args": {"text": "hello"}})
    assert result.status_code == 200
    assert result.json() == {"name": "echo", "result": "hello", "gated": True}
    for args in ({"approved": True}, {"user": "system"}, {"text": ["not a string"]}):
        response = client.post(url, json={"name": "echo", "args": args})
        assert response.status_code == 400
        assert response.json()["detail"]["code"] == "TOOL_CONTRACT_ERROR"
    denied = client.post(url, json={"name": "crew_run", "args": {"prompt": "test"}})
    assert denied.status_code == 403
    assert denied.json()["detail"]["code"] == "SECURITY_ERROR"


def test_v1_runs_named_production_agent_without_leaking_instances(monkeypatch):
    from fastapi.testclient import TestClient

    from agents import manager
    from agents.base import AgentResult, BaseAgent
    from interfaces.api.main import app

    class LocalAgent(BaseAgent):
        def run(self, task, context=None):
            return AgentResult(success=True, output=task)

    registry = manager.AgentManager()
    registry.register_type("react", LocalAgent, production=True)
    registry.register_type("experimental", LocalAgent)
    monkeypatch.setattr(manager, "agent_manager", registry)
    existing = registry.create("react")
    client = TestClient(app)
    assert client.get("/api/v1/agents").json() == {
        "agents": ["react", "experimental"],
        "production": ["react"],
        "experimental": ["experimental"],
    }
    for agent in ("react", existing.id):
        response = client.post(
            "/api/v1/agents/run", json={"agent": agent, "task": "ping"}
        )
        assert response.status_code == 200
        assert response.json()["output"] == "ping"
    assert [row["id"] for row in registry.list_agents()] == [existing.id]
    denied = client.post(
        "/api/v1/agents/run", json={"agent": "experimental", "task": "ping"}
    )
    assert denied.status_code == 404


def test_v1_retrieval_translates_limit_and_self_view_returns_body(monkeypatch):
    from fastapi.testclient import TestClient

    from interfaces.api.main import app
    from memory.retrieve import UnifiedRetriever

    def retrieve(self, query, top_k):
        return {"query": query, "limit": top_k}

    monkeypatch.setattr(UnifiedRetriever, "retrieve", retrieve)
    client = TestClient(app)
    query = {"query": "sample", "limit": 3}
    response = client.post("/api/v1/memory/retrieve", json=query)
    assert response.status_code == 200
    assert response.json() == query
    view = client.get("/api/v1/self/view").json()["view"]
    assert view["identity"] == "Leon"
    assert "brain" in view["cells"]


def test_v1_and_legacy_errors_hide_internal_details(monkeypatch):
    from fastapi.testclient import TestClient

    from core import bootstrap
    from interfaces.api.main import app

    def fail():
        raise RuntimeError("private error detail")

    monkeypatch.setattr(bootstrap, "leon_status", fail)
    client = TestClient(app)
    for path in ("/api/v1/status", "/status"):
        response = client.get(path)
        assert response.status_code == 500
        assert response.json()["detail"]["code"] == "INTERNAL_OPERATION_ERROR"
        assert "private error detail" not in response.text


def test_v1_models_endpoint():
    try:
        from fastapi.testclient import TestClient
    except Exception:
        return

    from interfaces.api.main import app

    client = TestClient(app)
    r = client.get("/api/v1/models")
    assert r.status_code == 200
    data = r.json()
    assert "provider" in data
    assert "reachable" in data
