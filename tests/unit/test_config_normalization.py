from __future__ import annotations

import pytest


def test_llm_environment_values_are_bounded_or_fall_back(monkeypatch):
    import core.config as config_module

    monkeypatch.setenv("LEON_LLM_TIMEOUT", "invalid")
    monkeypatch.setenv("LEON_LLM_TEMPERATURE", "99")
    monkeypatch.setenv("LEON_LLM_MAX_TOKENS", "-10")
    monkeypatch.setenv("LEON_DEBUG", "off")

    cfg = config_module.load_config()
    assert cfg.llm.timeout == 120.0
    assert cfg.llm.temperature == 2.0
    assert cfg.llm.max_tokens == 1
    assert cfg.debug is False


@pytest.mark.parametrize(
    "provider, expected_model, expected_key",
    [
        ("openai", "gpt-4o-mini", "openai-key"),
        ("xai", "grok-3", "xai-key"),
        ("groq", "llama-3.3-70b-versatile", "groq-key"),
        ("ollama", "local-only", "ollama"),
    ],
)
def test_profile_model_and_credentials_are_provider_scoped(
    monkeypatch, tmp_path, provider, expected_model, expected_key
):
    from core.config import apply_desktop_profile, config, load_config
    from core.desktop_settings import save_desktop_settings

    for key in (
        "LEON_LLM_MODEL",
        "ZENTHON_LLM_MODEL",
        "LEON_LLM_API_KEY",
        "ZENTHON_LLM_API_KEY",
    ):
        monkeypatch.delenv(key, raising=False)
    for name in ("openai", "xai", "groq"):
        monkeypatch.setenv(f"{name.upper()}_API_KEY", f"{name}-key")
    monkeypatch.setenv("LEON_LLM_PROVIDER", provider)
    monkeypatch.setenv("LEON_DATA_DIR", str(tmp_path / "env-data"))
    monkeypatch.setenv("LEON_EVENT_PERSIST", "0")
    monkeypatch.setenv("LEON_SETTINGS_FILE", str(tmp_path / "settings.json"))
    save_desktop_settings({"model": "local-only"})
    cfg = load_config()
    assert cfg.llm.model == expected_model
    assert cfg.llm.api_key == expected_key
    for key in ("path", "llm", "events"):
        monkeypatch.setattr(config, key, getattr(cfg, key))
    apply_desktop_profile(tmp_path / "other-data", "new-local", True)
    assert config.llm.model == ("new-local" if provider == "ollama" else expected_model)
    assert config.path.data_dir == tmp_path / "env-data"
    assert not config.events.persist

    monkeypatch.setenv("ZENTHON_LLM_MODEL", "manual")
    assert load_config().llm.model == "manual"


def test_frozen_config_separates_user_files_from_bundled_resources(
    monkeypatch, tmp_path
):
    import sys
    from importlib import import_module

    module = import_module("core.config")
    bundle = tmp_path / "_internal"
    profile = tmp_path / "profile"
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(module, "_repo_root", lambda: bundle)
    monkeypatch.setenv("LEON_SETTINGS_FILE", str(profile / "settings.json"))
    monkeypatch.delenv("LEON_DATA_DIR", raising=False)
    monkeypatch.delenv("ZENTHON_DATA_DIR", raising=False)
    cfg = module.load_config()
    assert cfg.path.base_dir == bundle
    assert cfg.path.models_dir == bundle / "models"
    assert cfg.path.data_dir == profile / "data"
    assert cfg.path.logs_dir == profile / "logs"
    assert cfg.path.saved_models_dir.is_relative_to(profile)
    assert cfg.path.logs_dir.is_dir()
    assert not bundle.exists()
