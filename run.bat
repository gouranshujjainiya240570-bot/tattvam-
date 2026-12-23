@echo off
title TATTVAM - Beyond Travel, Into Tradition
echo Starting TATTVAM web server...
where python >nul 2>nul
if %ERRORLEVEL%==0 (
  python "%~dp0app.py"
) else if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
  "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" "%~dp0app.py"
) else (
  echo Python 3 was not found. Please install Python 3.10+ from https://www.python.org/
  pause
)
