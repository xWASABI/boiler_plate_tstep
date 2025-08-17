@echo off
REM Topstep API CLI Setup Script for Windows

echo 🚀 Topstep API CLI - Windows Setup
echo ===================================

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is required but not installed.
    echo Please download Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install wheel
echo 📦 Installing wheel...
python -m pip install wheel

REM Install dependencies
echo 📦 Installing dependencies...
python -m pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo ❌ Failed to install dependencies
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

REM Install package in development mode
if exist "setup.py" (
    echo 🔧 Installing package...
    python -m pip install -e .
)

REM Test imports
echo 🧪 Testing installation...
python -c "import requests, click, pandas, numpy; print('✅ All modules imported successfully')"

if %errorlevel% neq 0 (
    echo ❌ Import test failed
    pause
    exit /b 1
)

echo.
echo 🎉 SETUP COMPLETE!
echo ==================
echo ✅ Topstep API CLI has been successfully installed!
echo.
echo 📋 Next Steps:
echo    1. Activate environment: venv\Scripts\activate.bat
echo    2. Test CLI: python src\topstep_cli\cli.py --help
echo    3. Run interactive: python src\topstep_cli\interactive.py
echo.
echo 📖 Documentation available in docs\ folder
echo.
echo 🚀 Quick Start:
echo    venv\Scripts\activate.bat ^&^& python src\topstep_cli\interactive.py
echo.
pause
