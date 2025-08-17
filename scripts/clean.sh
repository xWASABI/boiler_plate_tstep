#!/bin/bash
# Clean Script - Reset project to original clean state
# This undoes everything the setup script created

set -e

echo "🧹 TOPSTEP CLI - CLEANUP SCRIPT"
echo "================================"
echo "This will remove all generated files and reset to clean state"
echo ""

# Function to prompt for confirmation
confirm() {
    read -p "⚠️  Are you sure you want to clean everything? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Cleanup cancelled"
        exit 1
    fi
}

# Confirm before proceeding
confirm

echo "🔄 Starting cleanup process..."

# Remove virtual environment
if [ -d "venv" ]; then
    echo "🗑️  Removing virtual environment..."
    rm -rf venv
    echo "   ✅ Virtual environment removed"
else
    echo "   ℹ️  No virtual environment found"
fi

# Remove Python cache and build files
echo "🧹 Cleaning Python cache files..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "*.pyo" -delete 2>/dev/null || true
find . -name "*.pyd" -delete 2>/dev/null || true
find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
rm -rf build/ dist/ 2>/dev/null || true
echo "   ✅ Python cache cleaned"

# Remove authentication files
echo "🔐 Removing authentication files..."
rm -rf ~/.topstep-cli 2>/dev/null || true
if [ -f "config/config.json" ]; then
    rm -f config/config.json
    echo "   ✅ Local config removed"
fi
echo "   ✅ Authentication files cleaned"

# Remove log files
echo "📋 Removing log files..."
find . -name "*.log" -delete 2>/dev/null || true
find . -name "*.out" -delete 2>/dev/null || true
echo "   ✅ Log files cleaned"

# Remove temporary and backup files
echo "🗑️  Removing temporary files..."
find . -name "*~" -delete 2>/dev/null || true
find . -name "*.bak" -delete 2>/dev/null || true
find . -name "*.tmp" -delete 2>/dev/null || true
find . -name ".DS_Store" -delete 2>/dev/null || true
find . -name "Thumbs.db" -delete 2>/dev/null || true
echo "   ✅ Temporary files cleaned"

# Remove any test or demo files created during development
echo "🧪 Removing test files..."
rm -f test_*.py 2>/dev/null || true
rm -f demo_*.py 2>/dev/null || true
rm -f *_test.py 2>/dev/null || true
rm -f example_*.py 2>/dev/null || true
echo "   ✅ Test files cleaned"

# Remove IDE and editor files
echo "💻 Removing IDE files..."
rm -rf .vscode/ .idea/ 2>/dev/null || true
find . -name "*.swp" -delete 2>/dev/null || true
find . -name "*.swo" -delete 2>/dev/null || true
echo "   ✅ IDE files cleaned"

# Reset executable permissions (make them non-executable)
echo "🔧 Resetting file permissions..."
if [ -f "topstep-cli" ]; then
    chmod -x topstep-cli
    echo "   ✅ topstep-cli permissions reset"
fi
if [ -f "topstep-interactive" ]; then
    chmod -x topstep-interactive
    echo "   ✅ topstep-interactive permissions reset"
fi

# Remove any generated documentation files (keep original docs)
echo "📚 Cleaning generated docs..."
rm -f CLEAN_BOILERPLATE_SUMMARY.md 2>/dev/null || true
rm -f BACKTEST_FIX_SUMMARY.md 2>/dev/null || true
rm -f IMPLEMENTATION_SUMMARY.md 2>/dev/null || true
echo "   ✅ Generated docs cleaned"

# Show what's left (clean state)
echo ""
echo "✅ CLEANUP COMPLETE!"
echo "================================"
echo "Project is now in clean state:"
echo ""
echo "📁 Remaining files:"
ls -la | grep -E "^(d|-).*\.(py|md|json|txt|sh)$" | head -10
echo ""
echo "🔄 To set up again, run:"
echo "   chmod +x scripts/setup.sh"
echo "   ./scripts/setup.sh"
echo ""
echo "📦 Current directory size:"
du -sh . 2>/dev/null || echo "   Unable to calculate size"
echo ""
echo "🎯 Project is ready for fresh installation or distribution!"
