@echo off
chcp 65001 >nul
setlocal
set "SCRIPT=%~dp0scripts\prepare_job.ps1"
set "PWSH=C:\Program Files\PowerShell\7\pwsh.exe"
if exist "%PWSH%" (
  "%PWSH%" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -VideoPath "%~1"
) else (
  powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -VideoPath "%~1"
)
if errorlevel 1 goto :error
exit /b 0

:error
echo.
echo Başlatma tamamlanamadı. Yukarıdaki hata ayrıntısını kontrol edin.
pause
exit /b 1
