@echo off
REM Start only the local API. The source launcher uses the supervisor.
setlocal
set "ROOT=%~dp0"
if exist "%ROOT%Zenthon.exe" (
  "%ROOT%Zenthon.exe" --api
  exit /b
)
if exist "%ROOT%..\scripts\run_supervised_api.py" (
  set "ROOT=%~dp0.."
)
pushd "%ROOT%"
set LEON_API_HOST=127.0.0.1
set LEON_API_PORT=8000
python scripts\run_supervised_api.py
if errorlevel 1 python -m core.supervisor
popd
endlocal
