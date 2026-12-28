"""
Archival Memory – uzunmüddətli arxiv qatı (MemGPT-inspired tier).

Working / session qısa qalır; vacib bilik buraya köçürülür.
"""

from __future__ import annotations

import hashlib
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.logger import logger
from core.persistence import read_json, write_json


def archival_path() -> Path:
    from core.config import config

    return Path(config.path.memory_dir) / "archival.json"


class ArchivalMemory:
    def __init__(self, path: Path | str | None = None):
        self.path = Path(path) if path is not None else archival_path()
        self._store: Dict[str, Dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        stored = read_json(self.path, default={})
        if isinstance(stored, dict):
            self._store = {
                key: item
                for key, item in stored.items()
                if isinstance(item, dict) and isinstance(item.get("text"), str)
            }

    def _save(self) -> None:
        try:
            write_json(self.path, self._store)
        except Exception as e:
            logger.warning(f"Archival save failed: {e}")

    def store(
        self, text: str, tags: Optional[List[str]] = None, importance: float = 0.5
    ) -> str:
        key = hashlib.md5(text.encode()).hexdigest()[:12]
        self._store[key] = {
            "text": text,
            "tags": tags or [],
            "importance": importance,
            "created_at": datetime.now().isoformat(),
            "access_count": 0,
        }
        self._save()
        return key

    def search(self, query: str, top_k: int = 5) -> List[str]:
        q = query.lower().split()
        scored = []
        for item in self._store.values():
            text = item["text"].lower()
            score = sum(1 for w in q if w in text) + item.get("importance", 0) * 0.5
            if score > 0:
                scored.append((score, item))
        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for _, item in scored[:top_k]:
            item["access_count"] = item.get("access_count", 0) + 1
            results.append(item["text"])
        if results:
            self._save()
        return results

    def count(self) -> int:
        return len(self._store)
