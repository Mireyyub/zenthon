from __future__ import annotations


def test_packaged_entry_routes_explicit_smoke_modes(monkeypatch):
    import interfaces.desktop.package_smoke as package_smoke
    import zenthon_desktop

    calls = []
    monkeypatch.setattr(
        package_smoke, "run_and_exit", lambda kind: calls.append(kind) or 0
    )
    assert zenthon_desktop.main(["--smoke"]) == 0
    assert zenthon_desktop.main(["--bridge-smoke"]) == 0
    assert calls == ["core", "bridge"]


def test_packaged_entry_rejects_unknown_argument():
    import zenthon_desktop

    assert zenthon_desktop.main(["--unknown"]) == 2


def test_packaged_desktop_uses_one_bridge_and_honors_leon_options(monkeypatch):
    import leon_desktop
    import zenthon_desktop
    from interfaces.desktop import runtime

    calls = []
    monkeypatch.setattr(
        leon_desktop, "_maybe_open_browser", lambda: calls.append("browser")
    )
    monkeypatch.setattr(leon_desktop, "run_desktop", lambda: calls.append("gui_only"))
    monkeypatch.setattr(runtime, "run_desktop", lambda port: calls.append(port))
    monkeypatch.setenv("LEON_API_PORT", "8012")
    monkeypatch.delenv("LEON_DESKTOP_NO_API", raising=False)
    assert zenthon_desktop.main([]) == 0
    assert calls == ["browser", 8012]

    monkeypatch.setenv("LEON_DESKTOP_NO_API", "1")
    assert zenthon_desktop.main([]) == 0
    assert calls == ["browser", 8012, "gui_only"]


def test_packaged_api_only_is_loopback_even_with_host_override(monkeypatch):
    import zenthon_desktop
    from interfaces.api import main

    hosts = []
    monkeypatch.setenv("LEON_API_HOST", "0.0.0.0")
    monkeypatch.setattr(main, "run", lambda host: hosts.append(host))
    assert zenthon_desktop.main(["--api"]) == 0
    assert hosts == ["127.0.0.1"]


def test_package_bridge_smoke_uses_real_loopback_server():
    from interfaces.desktop.package_smoke import bridge_smoke

    report = bridge_smoke()
    assert report["ok"] is True
    assert report["root"]["name"] == "Leon"
