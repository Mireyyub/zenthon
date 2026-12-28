"""
Leon / Zenthon – vahid konfiqurasiya.

Env:
  LEON_DATA_DIR, LEON_LLM_PROVIDER, LEON_LLM_MODEL, LEON_EMBED_MODEL,
  LEON_OLLAMA_HOST, LEON_LOG_LEVEL, ZENTHON_* (legacy aliases)
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

from core.desktop_settings import desktop_settings_path, load_desktop_settings


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _env(key: str, default: str = "", *aliases: str) -> str:
    for k in (key,) + aliases:
        v = os.getenv(k)
        if v is not None and str(v).strip() != "":
            return str(v).strip()
    return default


def _as_bool(value: str, default: bool) -> bool:
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    return default


def _bounded_int(value: str, default: int, minimum: int, maximum: int) -> int:
    try:
        return max(minimum, min(int(value), maximum))
    except (TypeError, ValueError):
        return default


def _bounded_float(value: str, default: float, minimum: float, maximum: float) -> float:
    try:
        return max(minimum, min(float(value), maximum))
    except (TypeError, ValueError):
        return default


@dataclass
class PathConfig:
    """Disk yolları – bütün persist data `leon_dir` altındadır."""

    base_dir: Path = field(default_factory=_repo_root)
    data_dir: Path = field(default_factory=lambda: _repo_root() / "data")
    leon_dir: Path = field(default_factory=lambda: _repo_root() / "data" / "leon")
    facts_dir: Path = field(
        default_factory=lambda: _repo_root() / "data" / "leon" / "facts"
    )
    graph_dir: Path = field(
        default_factory=lambda: _repo_root() / "data" / "leon" / "graph"
    )
    memory_dir: Path = field(
        default_factory=lambda: _repo_root() / "data" / "leon" / "memory"
    )
    learning_dir: Path = field(
        default_factory=lambda: _repo_root() / "data" / "leon" / "learning"
    )
    traces_dir: Path = field(
        default_factory=lambda: _repo_root() / "data" / "leon" / "traces"
    )
    checkpoints_dir: Path = field(
        default_factory=lambda: _repo_root() / "data" / "leon" / "checkpoints"
    )
    logs_dir: Path = field(default_factory=lambda: _repo_root() / "logs")
    models_dir: Path = field(default_factory=lambda: _repo_root() / "models")
    datasets_dir: Path = field(
        default_factory=lambda: _repo_root() / "data" / "datasets"
    )
    saved_models_dir: Path = field(
        default_factory=lambda: _repo_root() / "models" / "saved_models"
    )

    def ensure(self) -> "PathConfig":
        for p in (
            self.data_dir,
            self.leon_dir,
            self.facts_dir,
            self.graph_dir,
            self.memory_dir,
            self.learning_dir,
            self.traces_dir,
            self.checkpoints_dir,
            self.logs_dir,
            self.datasets_dir,
            self.saved_models_dir,
        ):
            Path(p).mkdir(parents=True, exist_ok=True)
        return self

    def as_dict(self) -> Dict[str, str]:
        return {
            "base_dir": str(self.base_dir),
            "data_dir": str(self.data_dir),
            "leon_dir": str(self.leon_dir),
            "facts_dir": str(self.facts_dir),
            "graph_dir": str(self.graph_dir),
            "memory_dir": str(self.memory_dir),
            "learning_dir": str(self.learning_dir),
            "traces_dir": str(self.traces_dir),
            "checkpoints_dir": str(self.checkpoints_dir),
            "logs_dir": str(self.logs_dir),
        }


@dataclass
class LLMSettings:
    provider: str = "ollama"
    base_url: str = "http://localhost:11434/v1"
    ollama_host: str = "http://localhost:11434"
    api_key: str = "ollama"
    model: str = "llama3.2:1b"
    embed_model: str = "nomic-embed-text"
    timeout: float = 120.0
    temperature: float = 0.4
    max_tokens: int = 1024

    def as_dict(self) -> Dict[str, Any]:
        return {
            "provider": self.provider,
            "base_url": self.base_url,
            "ollama_host": self.ollama_host,
            "model": self.model,
            "embed_model": self.embed_model,
            "timeout": self.timeout,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "api_key_set": bool(self.api_key),
        }


@dataclass
class ModelConfig:
    input_size: int = 784
    hidden_size: int = 128
    output_size: int = 10
    learning_rate: float = 0.001
    batch_size: int = 32
    epochs: int = 10
    dropout: float = 0.2
    activation: str = "relu"


@dataclass
class TrainingConfig:
    device: str = field(
        default_factory=lambda: (
            "cuda" if os.environ.get("CUDA_VISIBLE_DEVICES") else "cpu"
        )
    )
    mixed_precision: bool = True
    gradient_clip: Optional[float] = 1.0
    early_stopping_patience: int = 5


@dataclass
class EventSettings:
    """Limits for the local, privacy-aware desktop event read model."""

    persist: bool = True
    max_records: int = 500


@dataclass
class SystemConfig:
    path: PathConfig = field(default_factory=PathConfig)
    llm: LLMSettings = field(default_factory=LLMSettings)
    model: ModelConfig = field(default_factory=ModelConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    events: EventSettings = field(default_factory=EventSettings)
    debug: bool = True
    log_level: str = "INFO"
    ai_name: str = "Leon"

    def ensure_dirs(self) -> "SystemConfig":
        self.path.ensure()
        return self

    def load_config(self, config_file: Optional[str] = None) -> "SystemConfig":
        """Legacy instance API retained for integrations that reload settings."""
        return load_config(config_file)


def _build_paths(data_dir_default: Optional[str] = None) -> PathConfig:
    if data_dir_default is None:
        data_dir_default = load_desktop_settings().get("data_dir", "")
    data_override = _env("LEON_DATA_DIR", data_dir_default, "ZENTHON_DATA_DIR")
    if data_override:
        data_dir = Path(str(data_override)).expanduser()
    elif os.name == "nt" or getattr(sys, "frozen", False):
        data_dir = desktop_settings_path().parent / "data"
    else:
        data_dir = _repo_root() / "data"
    return paths_for_data_dir(data_dir)


def paths_for_data_dir(data_dir: Path) -> PathConfig:
    """Use the same layout for setup validation and the running application."""
    root = _repo_root()
    # PyInstaller's bundle holds resources and can be read-only or temporary.
    writable = desktop_settings_path().parent if getattr(sys, "frozen", False) else root
    leon_dir = data_dir / "leon"
    return PathConfig(
        base_dir=root,
        data_dir=data_dir,
        leon_dir=leon_dir,
        facts_dir=leon_dir / "facts",
        graph_dir=leon_dir / "graph",
        memory_dir=leon_dir / "memory",
        learning_dir=leon_dir / "learning",
        traces_dir=leon_dir / "traces",
        checkpoints_dir=leon_dir / "checkpoints",
        logs_dir=writable / "logs",
        models_dir=root / "models",
        datasets_dir=data_dir / "datasets",
        saved_models_dir=writable / "models" / "saved_models",
    )


def _build_llm(desktop_model: Optional[str] = None) -> LLMSettings:
    if desktop_model is None:
        desktop_model = load_desktop_settings().get("model", "")
    provider = _env(
        "LEON_LLM_PROVIDER", "ollama", "ZENTHON_LLM_PROVIDER", "LLM_PROVIDER"
    ).lower()
    ollama_host = _env(
        "LEON_OLLAMA_HOST", "http://localhost:11434", "OLLAMA_HOST"
    ).rstrip("/")
    presets = {
        "ollama": {
            "base_url": f"{ollama_host}/v1",
            "api_key": "ollama",
            "model": "llama3.2:1b",
        },
        "openai": {
            "base_url": "https://api.openai.com/v1",
            "api_key": "",
            "model": "gpt-4o-mini",
        },
        "xai": {
            "base_url": "https://api.x.ai/v1",
            "api_key": "",
            "model": "grok-3",
        },
        "groq": {
            "base_url": "https://api.groq.com/openai/v1",
            "api_key": "",
            "model": "llama-3.3-70b-versatile",
        },
    }
    preset = presets.get(provider, presets["ollama"])
    # A provider-specific credential must never be used for another provider.
    key_aliases = {
        "openai": ("OPENAI_API_KEY",),
        "xai": ("XAI_API_KEY",),
        "groq": ("GROQ_API_KEY",),
    }
    api_key = _env(
        "LEON_LLM_API_KEY",
        preset.get("api_key", ""),
        "ZENTHON_LLM_API_KEY",
        *key_aliases.get(provider, ()),
    )
    if provider == "ollama" and not api_key:
        api_key = "ollama"
    base_url = _env("LEON_LLM_BASE_URL", preset["base_url"], "ZENTHON_LLM_BASE_URL")
    default_model = (
        desktop_model if provider == "ollama" and desktop_model else preset["model"]
    )
    model = _env("LEON_LLM_MODEL", default_model, "ZENTHON_LLM_MODEL")
    embed_model = _env("LEON_EMBED_MODEL", "nomic-embed-text", "ZENTHON_EMBED_MODEL")
    return LLMSettings(
        provider=provider,
        base_url=base_url,
        ollama_host=ollama_host if provider == "ollama" else base_url,
        api_key=api_key,
        model=model,
        embed_model=embed_model,
        timeout=_bounded_float(
            _env("LEON_LLM_TIMEOUT", "120", "ZENTHON_LLM_TIMEOUT"),
            default=120.0,
            minimum=1.0,
            maximum=600.0,
        ),
        temperature=_bounded_float(
            _env("LEON_LLM_TEMPERATURE", "0.4", "ZENTHON_LLM_TEMPERATURE"),
            default=0.4,
            minimum=0.0,
            maximum=2.0,
        ),
        max_tokens=_bounded_int(
            _env("LEON_LLM_MAX_TOKENS", "1024", "ZENTHON_LLM_MAX_TOKENS"),
            default=1024,
            minimum=1,
            maximum=32768,
        ),
    )


def _event_persist(default: bool) -> bool:
    return _as_bool(_env("LEON_EVENT_PERSIST", "", "ZENTHON_EVENT_PERSIST"), default)


def load_config(config_file: Optional[str] = None) -> SystemConfig:
    """Env-dən SystemConfig qur. config_file hələ optional (Faza 1)."""
    desktop = load_desktop_settings()
    cfg = SystemConfig(
        path=_build_paths(desktop.get("data_dir", "")),
        llm=_build_llm(desktop.get("model", "")),
        model=ModelConfig(),
        training=TrainingConfig(),
        events=EventSettings(
            persist=_event_persist(desktop.get("event_persist", True)),
            max_records=_bounded_int(
                _env("LEON_EVENT_HISTORY_MAX", "500", "ZENTHON_EVENT_HISTORY_MAX"),
                default=500,
                minimum=10,
                maximum=5000,
            ),
        ),
        debug=_as_bool(_env("LEON_DEBUG", "1", "ZENTHON_DEBUG"), True),
        log_level=_env("LEON_LOG_LEVEL", "INFO", "ZENTHON_LOG_LEVEL").upper(),
        ai_name=_env("LEON_AI_NAME", "Leon"),
    )
    cfg.ensure_dirs()
    return cfg


def apply_desktop_profile(
    data_dir: Path | str, model: str, event_persist: bool
) -> SystemConfig:
    """Apply completed local first-run choices to the active process configuration."""
    config.path = _build_paths(str(Path(data_dir).expanduser().resolve())).ensure()
    if config.llm.provider == "ollama":
        config.llm.model = _env("LEON_LLM_MODEL", model, "ZENTHON_LLM_MODEL")
    config.events.persist = _event_persist(event_persist)
    return config


def save_config(cfg: SystemConfig, config_file: str) -> None:
    """Minimal JSON dump (opsional)."""
    import json

    payload = {
        "ai_name": cfg.ai_name,
        "log_level": cfg.log_level,
        "debug": cfg.debug,
        "paths": cfg.path.as_dict(),
        "llm": cfg.llm.as_dict(),
        "events": {
            "persist": cfg.events.persist,
            "max_records": cfg.events.max_records,
        },
    }
    Path(config_file).write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )


# Global – process start-da env oxunur
config: SystemConfig = load_config()
