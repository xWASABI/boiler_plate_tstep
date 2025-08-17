# Clean Script for PowerShell - Reset project to original clean state
# This undoes everything the setup script created

param(
    [switch]$Force
)

Write-Host ""
Write-Host "🧹 TOPSTEP CLI - CLEANUP SCRIPT (PowerShell)" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "This will remove all generated files and reset to clean state"
Write-Host ""

# Prompt for confirmation unless -Force is used
if (-not $Force) {
    $confirm = Read-Host "⚠️  Are you sure you want to clean everything? (y/N)"
    if ($confirm -ne 'y' -and $confirm -ne 'Y') {
        Write-Host "❌ Cleanup cancelled" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "🔄 Starting cleanup process..." -ForegroundColor Yellow

try {
    # Remove virtual environment
    if (Test-Path "venv") {
        Write-Host "🗑️  Removing virtual environment..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force "venv" -ErrorAction SilentlyContinue
        Write-Host "   ✅ Virtual environment removed" -ForegroundColor Green
    } else {
        Write-Host "   ℹ️  No virtual environment found" -ForegroundColor Gray
    }

    # Remove Python cache files
    Write-Host "🧹 Cleaning Python cache files..." -ForegroundColor Yellow
    Get-ChildItem -Recurse -Directory -Name "__pycache__" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    Get-ChildItem -Recurse -File -Include "*.pyc", "*.pyo", "*.pyd" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
    Get-ChildItem -Recurse -Directory -Name "*.egg-info" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force "build", "dist" -ErrorAction SilentlyContinue
    Write-Host "   ✅ Python cache cleaned" -ForegroundColor Green

    # Remove authentication files
    Write-Host "🔐 Removing authentication files..." -ForegroundColor Yellow
    $authPath = Join-Path $env:USERPROFILE ".topstep-cli"
    if (Test-Path $authPath) {
        Remove-Item -Recurse -Force $authPath -ErrorAction SilentlyContinue
    }
    if (Test-Path "config\config.json") {
        Remove-Item "config\config.json" -ErrorAction SilentlyContinue
    }
    Write-Host "   ✅ Authentication files cleaned" -ForegroundColor Green

    # Remove log files
    Write-Host "📋 Removing log files..." -ForegroundColor Yellow
    Get-ChildItem -Recurse -File -Include "*.log", "*.out" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
    Write-Host "   ✅ Log files cleaned" -ForegroundColor Green

    # Remove temporary and backup files
    Write-Host "🗑️  Removing temporary files..." -ForegroundColor Yellow
    Get-ChildItem -Recurse -File -Include "*~", "*.bak", "*.tmp", "Thumbs.db" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
    Write-Host "   ✅ Temporary files cleaned" -ForegroundColor Green

    # Remove test files
    Write-Host "🧪 Removing test files..." -ForegroundColor Yellow
    Get-ChildItem -File -Include "test_*.py", "demo_*.py", "*_test.py", "example_*.py" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
    Write-Host "   ✅ Test files cleaned" -ForegroundColor Green

    # Remove IDE files
    Write-Host "💻 Removing IDE files..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force ".vscode", ".idea" -ErrorAction SilentlyContinue
    Get-ChildItem -Recurse -File -Include "*.swp", "*.swo" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
    Write-Host "   ✅ IDE files cleaned" -ForegroundColor Green

    # Remove generated documentation
    Write-Host "📚 Cleaning generated docs..." -ForegroundColor Yellow
    Remove-Item "CLEAN_BOILERPLATE_SUMMARY.md", "BACKTEST_FIX_SUMMARY.md", "IMPLEMENTATION_SUMMARY.md" -ErrorAction SilentlyContinue
    Write-Host "   ✅ Generated docs cleaned" -ForegroundColor Green

    Write-Host ""
    Write-Host "✅ CLEANUP COMPLETE!" -ForegroundColor Green
    Write-Host "================================" -ForegroundColor Green
    Write-Host "Project is now in clean state" -ForegroundColor Green
    Write-Host ""
    Write-Host "🔄 To set up again, run:" -ForegroundColor Cyan
    Write-Host "   .\scripts\setup.ps1" -ForegroundColor White
    Write-Host ""
    Write-Host "🎯 Project is ready for fresh installation or distribution!" -ForegroundColor Green

} catch {
    Write-Host "❌ Error during cleanup: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
