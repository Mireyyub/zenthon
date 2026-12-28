; Per-user Leon / Zenthon installer. Startup is an optional component.
Unicode true
!include "MUI2.nsh"

!define APP_NAME "Leon"
!define APP_FULL "Leon AI Platform"
!define APP_EXE "Zenthon.exe"
!define APP_VERSION "0.8.0"
!define PROJECT_DIR "${__FILEDIR__}\.."
!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Zenthon"

Name "${APP_FULL}"
OutFile "${PROJECT_DIR}\dist\Zenthon-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Leon"
InstallDirRegKey HKCU "Software\Zenthon" "InstallDir"
RequestExecutionLevel user

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Leon core (required)" SecCore
  SectionIn RO
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File /r /x "*.log" "${PROJECT_DIR}\dist\Zenthon\*.*"
  CreateDirectory "$SMPROGRAMS\${APP_NAME}"
  CreateShortCut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}"
  CreateShortCut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Zenthon" "InstallDir" "$INSTDIR"
  WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayName" "${APP_FULL}"
  WriteRegStr HKCU "${UNINSTALL_KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayVersion" "${APP_VERSION}"
  WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoRepair" 1
  FileOpen $0 "$INSTDIR\VERSION.txt" w
  FileWrite $0 "Leon ${APP_VERSION}$\r$\n"
  FileWrite $0 "Entry: zenthon_desktop.py / ${APP_EXE}$\r$\n"
  FileWrite $0 "API default: http://127.0.0.1:8000$\r$\n"
  FileClose $0
SectionEnd

Section /o "Start with Windows (optional)" SecStartup
  SetShellVarContext current
  CreateShortCut "$SMSTARTUP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}"
SectionEnd

Section "Uninstall"
  SetShellVarContext current
  Delete "$SMSTARTUP\${APP_NAME}.lnk"
  Delete "$DESKTOP\${APP_NAME}.lnk"
  Delete "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk"
  RMDir "$SMPROGRAMS\${APP_NAME}"
  DeleteRegKey HKCU "${UNINSTALL_KEY}"
  DeleteRegValue HKCU "Software\Zenthon" "InstallDir"
  DeleteRegKey /ifempty HKCU "Software\Zenthon"
  ; Preserve the user's data, preferences and unrelated installation directory files.
  Delete "$INSTDIR\${APP_EXE}"
  Delete "$INSTDIR\Leon.cmd"
  Delete "$INSTDIR\Leon-API.cmd"
  Delete "$INSTDIR\PACKAGING.md"
  Delete "$INSTDIR\VERSION.txt"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir /r "$INSTDIR\_internal"
  RMDir "$INSTDIR"
SectionEnd

LangString DESC_SecCore ${LANG_ENGLISH} "Leon desktop shell + cognitive core (PyInstaller)."
LangString DESC_SecStartup ${LANG_ENGLISH} "Launch Leon when Windows starts (optional)."

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${SecCore} $(DESC_SecCore)
  !insertmacro MUI_DESCRIPTION_TEXT ${SecStartup} $(DESC_SecStartup)
!insertmacro MUI_FUNCTION_DESCRIPTION_END
