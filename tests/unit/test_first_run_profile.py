from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _isolated_profile(monkeypatch, tmp_path):
    for prefix in ("LEON_", "ZENTHON_"):
        for key in ("LLM_MODEL", "DATA_DIR", "EVENT_PERSIST"):
            monkeypatch.delenv(prefix + key, raising=False)
    monkeypatch.setenv("LEON_LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LEON_SETTINGS_FILE", str(tmp_path / "active-settings.json"))


def test_first_run_service_persists_profile_and_marks_completion(tmp_path: Path):
    from interfaces.desktop.first_run import FirstRunProfile, FirstRunService

    settings = tmp_path / "settings.json"
    service = FirstRunService(settings)
    assert service.should_show() is True

    completed = service.apply(
        FirstRunProfile(
            data_dir=str(tmp_path / "ZenthonData"),
            model="llama3.2:1b",
            performance_mode="low-resource",
            voice_consent=False,
            event_persist=True,
        )
    )

    assert completed.first_run_complete is True
    assert Path(completed.data_dir).is_dir()
    assert service.should_show() is False
    assert service.current_profile().model == "llama3.2:1b"


def test_desktop_settings_configure_next_process_data_and_model(
    monkeypatch, tmp_path: Path
):
    from core.desktop_settings import save_desktop_settings

    settings = tmp_path / "settings.json"
    selected_data = tmp_path / "selected-data"
    save_desktop_settings(
        {
            "data_dir": str(selected_data),
            "model": "llama3.2:3b",
            "event_persist": False,
        },
        settings,
    )
    monkeypatch.setenv("LEON_SETTINGS_FILE", str(settings))

    import core.config as config_module

    cfg = config_module.load_config()
    assert cfg.path.data_dir == selected_data
    assert cfg.llm.model == "llama3.2:3b"
    assert cfg.events.persist is False


def test_first_run_service_rejects_filesystem_root_as_data_dir(tmp_path: Path):
    from interfaces.desktop.first_run import FirstRunProfile, FirstRunService

    profile = FirstRunProfile(
        data_dir=Path(tmp_path).anchor,
        model="llama3.2:1b",
        performance_mode="low-resource",
        voice_consent=False,
        event_persist=True,
    )
    with pytest.raises(ValueError, match="filesystem root"):
        FirstRunService(tmp_path / "settings.json").apply(profile)


def test_first_run_profile_has_safe_hardware_recommendation():
    from interfaces.desktop.first_run import HardwareProfile

    profile = HardwareProfile.detect()
    assert profile.cpu_count >= 1
    assert profile.recommended_mode in {"low-resource", "balanced", "performance"}
    assert profile.recommended_model


@pytest.mark.parametrize(
    "provider, host", [("openai", "localhost"), ("ollama", "example.test")]
)
def test_model_health_never_probes_nonlocal_provider(monkeypatch, provider, host):
    from core.config import LLMSettings, config
    from interfaces.desktop.first_run import model_health

    monkeypatch.setattr(
        config, "llm", LLMSettings(provider=provider, base_url=f"https://{host}/v1")
    )
    monkeypatch.setattr(
        "httpx.get", lambda *a, **k: pytest.fail("Unexpected HTTP request")
    )
    report = model_health()
    assert report["status"] == "not-probed"
    assert report["reachable"] is False


def test_profile_reconfigures_cached_client_and_live_provider(monkeypatch, tmp_path):
    import httpx

    from brain.llm import client, provider
    from core.config import LLMSettings, config
    from core.event_bus import event_bus
    from interfaces.desktop.first_run import (
        FirstRunProfile,
        FirstRunService,
        model_health,
    )

    monkeypatch.setattr(config, "path", config.path)
    monkeypatch.setattr(config, "llm", LLMSettings(model="old", timeout=90))
    monkeypatch.setattr(event_bus, "reconfigure_read_model", lambda: None)
    monkeypatch.setattr(client, "_client", None)
    monkeypatch.setattr(provider, "_provider", None)
    monkeypatch.setattr(
        client.LLMClient, "complete", lambda self, *a, **k: self.config.model
    )
    previous = client.get_llm_client()
    adapter = provider.get_llm_provider()
    assert adapter.complete("test").text == "old"

    def probe(url, **kwargs):
        assert str(url) == "http://localhost:11434/api/tags"
        assert kwargs == {"timeout": 2, "trust_env": False, "follow_redirects": False}
        return httpx.Response(
            200, request=httpx.Request("GET", url), json={"models": [{"name": "new"}]}
        )

    monkeypatch.setattr(httpx, "get", probe)
    assert model_health(2)["models"] == ["new"]
    assert client.get_llm_client() is previous
    assert previous.config.timeout == 90
    FirstRunService().apply(
        FirstRunProfile(
            str(tmp_path / "data"), "new", "balanced", False, config.events.persist
        )
    )
    assert client.get_llm_client().config.model == "new"
    assert adapter.complete("test").text == "new"
    assert provider.get_llm_provider().complete("test").text == "new"


def test_invalid_directory_cannot_complete_profile(tmp_path):
    from interfaces.desktop.first_run import FirstRunProfile, FirstRunService

    settings = tmp_path / "settings.json"
    service = FirstRunService(settings)
    with pytest.raises(ValueError, match="data directory"):
        service.apply(FirstRunProfile(" ", "local", "balanced", False, True))
    (tmp_path / "leon").write_text("file where a directory is required")
    with pytest.raises(OSError):
        service.apply(FirstRunProfile(str(tmp_path), "local", "balanced", False, True))
    assert not settings.exists()


def test_corrupt_settings_cannot_grant_consent_or_skip_setup(tmp_path):
    from core.desktop_settings import load_desktop_settings

    settings = tmp_path / "settings.json"
    settings.write_bytes(b"\xff")
    assert load_desktop_settings(settings) == {}
    settings.write_text(
        '{"voice_consent":"false","first_run_complete":1,"profile_version":[],"model":"local"}'
    )
    assert load_desktop_settings(settings) == {"model": "local"}
