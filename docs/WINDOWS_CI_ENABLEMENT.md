# Windows desktop CI

The [CI workflow](../.github/workflows/ci-cd.yml) builds the desktop application on a Windows runner with Python 3.11, the core dependencies, Pillow, PyInstaller and NSIS. The build script runs both checks on the packaged executable before creating the installer.

- `Zenthon.exe --smoke` checks startup, reasoning, curriculum loading and persistence.
- `Zenthon.exe --bridge-smoke` opens a temporary loopback port, reads the API root and shuts down the server.

To repeat this build on Windows with NSIS installed, run these commands from the repository root in PowerShell.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-windows-build.txt Pillow
.\scripts\build_windows.ps1 -SkipVenv -Installer
```

The installer is written to `dist\Zenthon-Setup.exe`. Use the [full build](PACKAGING.md) for optional training and OpenCV dependencies. CI does not sign the executable or install it on a user's machine. Check setup, shortcuts, first launch, uninstallation and any signing requirements before release.
