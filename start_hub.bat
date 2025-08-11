@echo off
echo 🚀 Starting LangChain Practice Hub...
echo.
echo Checking Python installation...
python --version
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.8+ first.
    pause
    exit /b 1
)

echo.
echo 🌐 Starting web server...
python serve_hub.py

pause
