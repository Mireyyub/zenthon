# Leon packaging (Phase 11)

## Goal

Ship a **user-level Windows install** that starts Leon without requiring developers to know every module path.

## What Phase 11 delivers

| Item | Status |
|------|--------|
| `zenthon_desktop.py` packaged entry | Tkinter with an in-process loopback API |
| `leon_desktop.py` source entry | Tkinter with a supervised API process |
| PyInstaller script | `scripts/build_windows.ps1` |
| NSIS installer script | `windows/Zenthon.nsi` |
| Portable CMD launchers | `windows/Leon.cmd`, `Leon-API.cmd` |
| API-only launcher | `Zenthon.exe --api` when installed, `core.supervisor` from source |
| Tauri `.msi` / WebView2 product | **Not yet** (seed only) |

## Developer build

```powershell
.\scripts\build_windows.ps1
.\scripts\build_windows.ps1 -Installer   # requires NSIS
```

The default build creates an isolated environment with `requirements-full.txt`
and `requirements-windows-build.txt`. Use `-SkipVenv` to package an already
prepared Python environment, e.g. the core dependencies plus PyInstaller.
The build waits for both `--smoke` and `--bridge-smoke` before creating an
installer. Smoke checks use `build/smoke/` for their data. Use `-SkipSmoke`
only for a diagnostic build.

## End-user after install

1. Start **Leon** from Start Menu / Desktop shortcut → GUI + local API
2. Optional: React UI in browser after `npm run dev` in `ui/` (dev workflow)
3. Ollama offline is soft — app should still open

## Security

- Installer is **per-user** (`$LOCALAPPDATA`)
- API defaults to **127.0.0.1**
- Startup-with-Windows is **opt-in** section in NSIS

## Next (Phase 12)

E2E: install → launch → health → chat → shutdown → restart.
