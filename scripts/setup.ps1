# Topstep API CLI Setup Script for Windows PowerShell

Write-Host "🚀 Topstep API CLI - PowerShell Setup" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green

# Function to check if command exists
function Test-Command($cmdname) {
    return [bool](Get-Command -Name $cmdname -ErrorAction SilentlyContinue)
}

# Check if Python is available
if (Test-Command python) {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Python is required but not installed." -ForegroundColor Red
    Write-Host "Please download Python from https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Python version
try {
    $versionOutput = python -c "import sys; print('.'.join(map(str, sys.version_info[:2])))" 2>&1
    $version = [Version]$versionOutput
    if ($version -lt [Version]"3.7") {
        Write-Host "❌ Python 3.7+ is required. Found: $versionOutput" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
} catch {
    Write-Host "⚠️  Could not determine Python version, continuing..." -ForegroundColor Yellow
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Blue
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to create virtual environment" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
}

# Activate virtual environment
Write-Host "🔧 Activating virtual environment..." -ForegroundColor Blue
& "venv\Scripts\Activate.ps1"

# Upgrade pip
Write-Host "⬆️  Upgrading pip..." -ForegroundColor Blue
python -m pip install --upgrade pip

# Install wheel
Write-Host "📦 Installing wheel..." -ForegroundColor Blue
python -m pip install wheel

# Install dependencies
Write-Host "📦 Installing dependencies..." -ForegroundColor Blue
python -m pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    Write-Host "Please check your internet connection and try again" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Install package in development mode
if (Test-Path "setup.py") {
    Write-Host "🔧 Installing package in development mode..." -ForegroundColor Blue
    python -m pip install -e .
}

# Test imports
Write-Host "🧪 Testing installation..." -ForegroundColor Blue
python -c "import requests, click, pandas, numpy; print('✅ All modules imported successfully')"

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Import test failed" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "🎉 SETUP COMPLETE!" -ForegroundColor Green
Write-Host "==================" -ForegroundColor Green
Write-Host "✅ Topstep API CLI has been successfully installed!" -ForegroundColor Green

Write-Host ""
Write-Host "📋 Next Steps:" -ForegroundColor Cyan
Write-Host "   1. Activate environment: venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "   2. Test CLI: python src\topstep_cli\cli.py --help" -ForegroundColor White
Write-Host "   3. Run interactive: python src\topstep_cli\interactive.py" -ForegroundColor White

Write-Host ""
Write-Host "📖 Documentation available in docs\ folder" -ForegroundColor Cyan

Write-Host ""
Write-Host "🚀 Quick Start:" -ForegroundColor Green
Write-Host "   venv\Scripts\Activate.ps1; python src\topstep_cli\interactive.py" -ForegroundColor White

Write-Host ""
Read-Host "Press Enter to exit"
