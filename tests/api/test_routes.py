import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from asoagent.api.deps import get_graph
from asoagent.api.main import create_app


class _FakeGraph:
    async def ainvoke(self, state, config=None):
        last_user_message = state["messages"][-1]["content"]
        return {"messages": [AIMessage(content=f"echo: {last_user_message}")]}


@pytest.fixture
def client():
    app = create_app()
    app.dependency_overrides[get_graph] = lambda: _FakeGraph()
    # Deliberately not using `with TestClient(app)` — that would run the real
    # lifespan (init_graph -> build_graph -> requires OPENAI_API_KEY/TAVILY_API_KEY).
    # The dependency override above is enough to exercise the routes.
    c = TestClient(app)
    yield c
    app.dependency_overrides.clear()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat(client):
    response = client.post("/chat", json={"message": "hi", "thread_id": "t1"})
    assert response.status_code == 200
    body = response.json()
    assert body["reply"] == "echo: hi"
    assert body["thread_id"] == "t1"


@pytest.mark.parametrize(
    "path,payload",
    [
        ("/keyword-research", {"topic": "fitness"}),
        ("/competitor-analysis", {"app_name": "Strava"}),
        ("/metadata-optimization", {"app_name": "Strava"}),
        ("/review-analysis", {"app_name": "Strava"}),
        ("/ranking-check", {"term": "running", "app_name": "Strava"}),
    ],
)
def test_feature_routes(client, path, payload):
    response = client.post(path, json=payload)
    assert response.status_code == 200
    assert "echo:" in response.json()["result"]
