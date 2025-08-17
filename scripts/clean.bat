@echo off
REM Clean Script for Windows - Reset project to original clean state
REM This undoes everything the setup script created

echo.
echo 🧹 TOPSTEP CLI - CLEANUP SCRIPT (Windows)
echo =========================================
echo This will remove all generated files and reset to clean state
echo.

REM Prompt for confirmation
set /p "confirm=⚠️  Are you sure you want to clean everything? (y/N): "
if /i not "%confirm%"=="y" (
    echo ❌ Cleanup cancelled
    exit /b 1
)

echo.
echo 🔄 Starting cleanup process...

REM Remove virtual environment
if exist "venv" (
    echo 🗑️  Removing virtual environment...
    rmdir /s /q "venv" 2>nul
    echo    ✅ Virtual environment removed
) else (
    echo    ℹ️  No virtual environment found
)

REM Remove Python cache files
echo 🧹 Cleaning Python cache files...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d" 2>nul
del /s /q "*.pyc" 2>nul
del /s /q "*.pyo" 2>nul
del /s /q "*.pyd" 2>nul
for /d /r . %%d in (*.egg-info) do @if exist "%%d" rd /s /q "%%d" 2>nul
if exist "build" rmdir /s /q "build" 2>nul
if exist "dist" rmdir /s /q "dist" 2>nul
echo    ✅ Python cache cleaned

REM Remove authentication files
echo 🔐 Removing authentication files...
if exist "%USERPROFILE%\.topstep-cli" rmdir /s /q "%USERPROFILE%\.topstep-cli" 2>nul
if exist "config\config.json" del "config\config.json" 2>nul
echo    ✅ Authentication files cleaned

REM Remove log files
echo 📋 Removing log files...
del /s /q "*.log" 2>nul
del /s /q "*.out" 2>nul
echo    ✅ Log files cleaned

REM Remove temporary and backup files
echo 🗑️  Removing temporary files...
del /s /q "*~" 2>nul
del /s /q "*.bak" 2>nul
del /s /q "*.tmp" 2>nul
del /s /q "Thumbs.db" 2>nul
echo    ✅ Temporary files cleaned

REM Remove test files
echo 🧪 Removing test files...
del /q "test_*.py" 2>nul
del /q "demo_*.py" 2>nul
del /q "*_test.py" 2>nul
del /q "example_*.py" 2>nul
echo    ✅ Test files cleaned

REM Remove IDE files
echo 💻 Removing IDE files...
if exist ".vscode" rmdir /s /q ".vscode" 2>nul
if exist ".idea" rmdir /s /q ".idea" 2>nul
del /s /q "*.swp" 2>nul
del /s /q "*.swo" 2>nul
echo    ✅ IDE files cleaned

REM Remove generated documentation
echo 📚 Cleaning generated docs...
del /q "CLEAN_BOILERPLATE_SUMMARY.md" 2>nul
del /q "BACKTEST_FIX_SUMMARY.md" 2>nul
del /q "IMPLEMENTATION_SUMMARY.md" 2>nul
echo    ✅ Generated docs cleaned

echo.
echo ✅ CLEANUP COMPLETE!
echo ================================
echo Project is now in clean state
echo.
echo 🔄 To set up again, run:
echo    scripts\setup.bat
echo.
echo 🎯 Project is ready for fresh installation or distribution!
echo.
pause
