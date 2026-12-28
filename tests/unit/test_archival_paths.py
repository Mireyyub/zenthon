from brain.orchestrator import BrainOrchestrator
from memory.archival import ArchivalMemory


def test_archive_uses_active_profile_and_skips_empty_writes(tmp_path, monkeypatch):
    from core.config import config

    monkeypatch.chdir(tmp_path)
    first = tmp_path / "first" / "memory"
    monkeypatch.setattr(config.path, "memory_dir", first)
    orchestrator = BrainOrchestrator()
    assert orchestrator.archival.search("example") == []
    assert not first.exists()
    orchestrator.archival.store("example")
    assert (first / "archival.json").is_file()
    assert ArchivalMemory().search("example") == ["example"]
    assert not (tmp_path / ".zenthon_archival.json").exists()

    monkeypatch.setattr(config.path, "memory_dir", tmp_path / "second" / "memory")
    assert orchestrator.archival.count() == 0
    assert ArchivalMemory(first / "archival.json").count() == 1
