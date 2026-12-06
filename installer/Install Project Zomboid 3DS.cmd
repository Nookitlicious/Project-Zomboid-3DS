@echo off
cd /d "%~dp0"
where pyw.exe >nul 2>&1
if not errorlevel 1 (
  start "" pyw.exe -3 "%~dp0installer.pyw"
  exit /b
)
where py.exe >nul 2>&1
if not errorlevel 1 (
  start "" py.exe -3 "%~dp0installer.pyw"
  exit /b
)
echo This is the developer test installer. Python 3.11 or newer is required.
echo The public installer will not require manual Python commands.
pause
