@echo off
setlocal
cd /d "%~dp0"
python "%~dp0prepare_models.py"
set "model_status=%errorlevel%"
if "%model_status%"=="0" echo Model archives are ready in release-assets.
if not "%model_status%"=="0" echo Download did not finish. See the message above and rerun to continue.
pause
exit /b %model_status%
