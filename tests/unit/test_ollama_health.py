import io
from urllib.error import URLError

from brain.llm.client import LLMClient, LLMConfig


def test_local_health_only_reads_model_names(monkeypatch):
    def tags(url, timeout):
        assert url == "http://localhost:11434/api/tags"
        assert 0 < timeout < 1
        return io.BytesIO(b'{"models":[{"name":"local:latest"}]}')

    monkeypatch.setattr("urllib.request.urlopen", tags)
    client = LLMClient(LLMConfig(model="local"))
    assert client.health_check()["reachable"]
    client.config.model = "missing"
    assert not client.health_check()["reachable"]


def test_refused_local_service_does_not_block_every_operation(monkeypatch):
    requests = []
    now = [100.0]

    def refused(url, timeout):
        requests.append(url)
        raise URLError("connection refused")

    monkeypatch.setattr("urllib.request.urlopen", refused)
    monkeypatch.setattr("brain.llm.client.time.monotonic", lambda: now[0])
    client = LLMClient(LLMConfig())
    assert not client.health_check()["reachable"]
    assert client.complete("hello") is None
    assert client.embed("hello") is None
    assert client.list_models() == []
    assert len(requests) == 1
    now[0] += 6
    assert client.complete("hello") is None
    assert len(requests) == 2
