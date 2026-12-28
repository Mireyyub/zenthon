"""Small, local-only settings store used before the full application config loads."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

_SETTING_TYPES = {
    "data_dir": str,
    "event_persist": bool,
    "first_run_complete": bool,
    "model": str,
    "performance_mode": str,
    "profile_version": int,
    "voice_consent": bool,
}


def _preferences(values: Dict[str, Any]) -> Dict[str, Any]:
    """Do not interpret malformed values such as the string 'false' as consent."""
    result = {}
    for key, expected in _SETTING_TYPES.items():
        value = values.get(key)
        if type(value) is not expected:
            continue
        if isinstance(value, str) and (not value.strip() or "\x00" in value):
            continue
        result[key] = value
    return result


def desktop_settings_path() -> Path:
    """Return the writable per-user configuration path, never the install folder."""
    override = os.getenv("LEON_SETTINGS_FILE")
    if override:
        return Path(override).expanduser()
    if os.name == "nt":
        root = Path(os.getenv("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        return root / "Zenthon" / "settings.json"
    return Path.home() / ".local" / "share" / "zenthon" / "settings.json"


def load_desktop_settings(path: Optional[Path | str] = None) -> Dict[str, Any]:
    candidate = Path(path) if path else desktop_settings_path()
    try:
        loaded = json.loads(candidate.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            return _preferences(loaded)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError):
        pass
    return {}


def save_desktop_settings(
    values: Dict[str, Any], path: Optional[Path | str] = None
) -> Dict[str, Any]:
    """Atomically store the allowlisted, non-secret desktop preferences."""
    candidate = Path(path) if path else desktop_settings_path()
    payload = _preferences(values)
    candidate.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".zenthon_", suffix=".json", dir=str(candidate.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, candidate)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise
    return payload


def update_desktop_settings(
    values: Dict[str, Any], path: Optional[Path | str] = None
) -> Dict[str, Any]:
    candidate = Path(path) if path else desktop_settings_path()
    merged = load_desktop_settings(candidate)
    merged.update(values)
    return save_desktop_settings(merged, candidate)
