param(
    [switch]$Installer,
    [switch]$SkipVenv,
    [switch]$SkipSmoke
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw "Windows package build only supported on Windows."
}

function Invoke-BuildStep {
    param([string]$Program)
    & $Program @args
    if ($LASTEXITCODE -ne 0) {
        throw "$Program $args failed with exit code $LASTEXITCODE"
    }
}

$SystemPython = (Get-Command python.exe -ErrorAction Stop).Source
if ($SkipVenv) {
    # Reuse the caller's active environment without installing extra packages.
    $BuildPython = $SystemPython
} else {
    $BuildPython = Join-Path $Root "build\venv\Scripts\python.exe"
    if (-not (Test-Path $BuildPython)) {
        Invoke-BuildStep $SystemPython -m venv build\venv
    }
    Invoke-BuildStep $BuildPython -m pip install --upgrade pip
    Invoke-BuildStep $BuildPython -m pip install -r requirements-full.txt -r requirements-windows-build.txt
}

# Keep local profiles and persisted user data out of package discovery and smoke tests.
$OldDataDir = $env:LEON_DATA_DIR
$OldSettings = $env:LEON_SETTINGS_FILE
try {
    $env:LEON_DATA_DIR = Join-Path $Root "build\smoke\data"
    $env:LEON_SETTINGS_FILE = Join-Path $Root "build\smoke\settings.json"
    Invoke-BuildStep $BuildPython -c "import tkinter, fastapi, uvicorn, PyInstaller"
    # The desktop entry shares Leon's options with leon_desktop.py. React is
    # developed separately and the user-writable data directory is never copied.
    Invoke-BuildStep $BuildPython -m PyInstaller --noconfirm --clean --windowed --name Zenthon `
        --specpath build --paths $Root `
        --collect-data curriculum --collect-data interfaces `
        --collect-submodules core --collect-submodules brain --collect-submodules interfaces `
        --hidden-import tkinter --hidden-import uvicorn --hidden-import fastapi `
        zenthon_desktop.py

    $OutApp = Join-Path $Root "dist\Zenthon"
    $ExePath = Join-Path $OutApp "Zenthon.exe"
    if (-not (Test-Path $ExePath)) {
        throw "PyInstaller output was not found: $ExePath"
    }
    Copy-Item "windows\Leon.cmd", "windows\Leon-API.cmd", "docs\PACKAGING.md" -Destination $OutApp -Force

    if (-not $SkipSmoke) {
        foreach ($Mode in "--smoke", "--bridge-smoke") {
            Write-Host "Running Zenthon.exe $Mode"
            # PowerShell does not wait for a windowed executable with & alone.
            $Process = Start-Process -FilePath $ExePath -ArgumentList $Mode -WindowStyle Hidden -PassThru -Wait
            if ($Process.ExitCode -ne 0) {
                throw "Zenthon.exe $Mode failed with exit code $($Process.ExitCode)"
            }
        }
    }
} finally {
    $env:LEON_DATA_DIR = $OldDataDir
    $env:LEON_SETTINGS_FILE = $OldSettings
}

if ($Installer) {
    $MakeNsis = (Get-Command makensis.exe -ErrorAction SilentlyContinue).Source
    if (-not $MakeNsis) {
        $MakeNsis = @(
            "${env:ProgramFiles(x86)}\NSIS\makensis.exe",
            "$env:ProgramFiles\NSIS\makensis.exe"
        ) | Where-Object { Test-Path $_ } | Select-Object -First 1
    }
    if (-not $MakeNsis) {
        throw "NSIS not found. Install NSIS, then re-run with -Installer."
    }
    Invoke-BuildStep $MakeNsis "$Root\windows\Zenthon.nsi"
    Write-Host "Installer: $Root\dist\Zenthon-Setup.exe"
}

Write-Host "Build done: $ExePath"
