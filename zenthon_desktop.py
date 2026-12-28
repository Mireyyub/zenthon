"""Windows desktop and package checks, using one in-process loopback server."""

from __future__ import annotations

import os
import sys


def run_desktop() -> None:
    import leon_desktop
    from interfaces.desktop.runtime import run_desktop as run_with_bridge

    if os.getenv("LEON_DESKTOP_NO_API", "").strip() in ("1", "true", "True"):
        leon_desktop.run_desktop()
        return

    # A frozen sys.executable cannot run `python -m uvicorn`. Keep the
    # supervised source entry separate and start the bridge after profile setup.
    leon_desktop._maybe_open_browser()
    run_with_bridge(port=int(os.getenv("LEON_API_PORT") or "8000"))


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if args in (["--smoke"], ["--bridge-smoke"]):
        from interfaces.desktop.package_smoke import run_and_exit

        return run_and_exit("core" if args[0] == "--smoke" else "bridge")
    if args == ["--api"]:
        from interfaces.api.main import run

        run(host="127.0.0.1")
        return 0
    if args:
        print("Usage: Zenthon.exe [--api | --smoke | --bridge-smoke]", file=sys.stderr)
        return 2
    run_desktop()
    return 0


if __name__ == "__main__":
    from multiprocessing import freeze_support

    freeze_support()
    # Windowed PyInstaller executables have no standard streams. Uvicorn's
    # logging formatters call isatty() on these even when access logs are off.
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")
    raise SystemExit(main())
