@echo off
setlocal
set "FXEA_PYTHON=C:\Python314\python.exe"
if exist "%FXEA_PYTHON%" goto run
where py >nul 2>nul
if errorlevel 1 goto missing
set "FXEA_PYTHON=py"
:run
if /I "%FXEA_PYTHON%"=="py" (
  py -3 "%~dp0..\research\python\evidence_manager.py"
) else (
  "%FXEA_PYTHON%" "%~dp0..\research\python\evidence_manager.py"
)
set "FXEA_RESULT=%ERRORLEVEL%"
echo.
if not "%FXEA_RESULT%"=="0" echo Evidence Manager failed. No release approval inferred.
pause
exit /b %FXEA_RESULT%
:missing
echo Python 3 was not found. Install Python 3.11+ or use C:\Python314\python.exe.
pause
exit /b 2
