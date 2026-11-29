@echo off
chcp 65001 >nul
setlocal
set "SCRIPT=%~dp0scripts\prepare_job.ps1"
where pwsh.exe >nul 2>&1
if %ERRORLEVEL% EQU 0 (
  pwsh.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -VideoPath "%~1" -NoApp
) else (
  powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -VideoPath "%~1" -NoApp
)
pause

