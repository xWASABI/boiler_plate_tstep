#!/bin/bash

# Topstep API CLI Setup Script
# Comprehensive installation with error handling and system checks
# Includes full automation system deployment for easy user setup

set -e  # Exit on any error

echo "🚀 Topstep API CLI - Complete Automation Setup"
echo "================================================"
echo "🎯 RSI Strategy Automation & Backtesting System"
echo "================================================"

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Function to check command availability
check_command() {
    if command -v "$1" &> /dev/null; then
        return 0
    else
        return 1
    fi
}

# Function to get Python version
get_python_version() {
    python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))"
}

# Function to compare version numbers
version_ge() {
    printf '%s\n%s\n' "$2" "$1" | sort -V -C
}

echo "🔍 System Requirements Check"
echo "----------------------------"

# Check OS
OS="$(uname -s)"
case "${OS}" in
    Linux*)     MACHINE=Linux;;
    Darwin*)    MACHINE=Mac;;
    CYGWIN*)    MACHINE=Cygwin;;
    MINGW*)     MACHINE=MinGw;;
    *)          MACHINE="UNKNOWN:${OS}"
esac
print_info "Operating System: $MACHINE"

# Check Python 3
if check_command python3; then
    PYTHON_VERSION=$(get_python_version)
    if version_ge "$PYTHON_VERSION" "3.7"; then
        print_status "Python 3 found: v$PYTHON_VERSION"
    else
        print_error "Python 3.7+ is required. Found: v$PYTHON_VERSION"
        echo "Please upgrade Python and try again."
        exit 1
    fi
else
    print_error "Python 3 is required but not installed."
    echo ""
    echo "📥 Installation Instructions:"
    case "$MACHINE" in
        Mac)
            echo "   brew install python3"
            echo "   or download from: https://www.python.org/downloads/"
            ;;
        Linux)
            echo "   sudo apt-get update && sudo apt-get install python3 python3-pip python3-venv"
            echo "   or: sudo yum install python3 python3-pip"
            ;;
        *)
            echo "   Download from: https://www.python.org/downloads/"
            ;;
    esac
    exit 1
fi

# Check pip
if check_command pip3; then
    print_status "pip3 found"
elif python3 -m pip --version &> /dev/null; then
    print_status "pip found via python3 -m pip"
    alias pip3="python3 -m pip"
else
    print_error "pip is required but not found."
    echo "Please install pip and try again."
    exit 1
fi

# Check venv module
if python3 -c "import venv" 2>/dev/null; then
    print_status "venv module available"
else
    print_error "Python venv module not found."
    echo "On Ubuntu/Debian: sudo apt-get install python3-venv"
    exit 1
fi

echo ""
echo "📦 Virtual Environment Setup"
echo "----------------------------"

# Remove existing venv if it's corrupted
if [ -d "venv" ]; then
    if [ ! -f "venv/bin/activate" ] && [ ! -f "venv/Scripts/activate" ]; then
        print_warning "Corrupted virtual environment detected. Removing..."
        rm -rf venv
    fi
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_info "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -eq 0 ]; then
        print_status "Virtual environment created"
    else
        print_error "Failed to create virtual environment"
        exit 1
    fi
else
    print_status "Virtual environment already exists"
fi

# Determine activation script path
if [ -f "venv/bin/activate" ]; then
    ACTIVATE_PATH="venv/bin/activate"
elif [ -f "venv/Scripts/activate" ]; then
    ACTIVATE_PATH="venv/Scripts/activate"
else
    print_error "Cannot find activation script"
    exit 1
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source "$ACTIVATE_PATH"
print_status "Virtual environment activated"

# Verify Python in venv
if python --version &> /dev/null; then
    VENV_PYTHON_VERSION=$(python -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
    print_status "Virtual environment Python: v$VENV_PYTHON_VERSION"
else
    print_error "Python not working in virtual environment"
    exit 1
fi

echo ""
echo "⬆️  Package Installation"
echo "----------------------"

# Upgrade pip in virtual environment
print_info "Upgrading pip..."
python -m pip install --upgrade pip
if [ $? -eq 0 ]; then
    print_status "pip upgraded successfully"
else
    print_warning "pip upgrade failed, continuing with existing version"
fi

# Install wheel for better package compilation
print_info "Installing wheel..."
python -m pip install wheel
if [ $? -eq 0 ]; then
    print_status "wheel installed"
else
    print_warning "wheel installation failed, continuing anyway"
fi

# Install dependencies
print_info "Installing dependencies from requirements.txt..."
if [ -f "requirements.txt" ]; then
    python -m pip install -r requirements.txt
    if [ $? -eq 0 ]; then
        print_status "Dependencies installed successfully"
    else
        print_error "Failed to install dependencies"
        echo ""
        echo "🔧 Troubleshooting:"
        echo "   - Check internet connection"
        echo "   - Try: python -m pip install --upgrade pip"
        echo "   - Try: python -m pip install -r requirements.txt --verbose"
        exit 1
    fi
else
    print_error "requirements.txt not found"
    exit 1
fi

echo ""
echo "� Application Setup"
echo "-------------------"

# Install package in development mode
print_info "Installing package in development mode..."
if [ -f "setup.py" ]; then
    python -m pip install -e .
    if [ $? -eq 0 ]; then
        print_status "Package installed in development mode"
    else
        print_warning "Development installation failed, continuing with direct execution"
    fi
fi

# Make entry points executable
print_info "Setting up entry points..."
if [ -f "topstep-cli" ]; then
    chmod +x topstep-cli
    print_status "topstep-cli made executable"
else
    print_warning "topstep-cli file not found"
fi

if [ -f "topstep-interactive" ]; then
    chmod +x topstep-interactive
    print_status "topstep-interactive made executable"
else
    print_warning "topstep-interactive file not found"
fi

# Create config directory if it doesn't exist
if [ ! -d "$HOME/.topstep-cli" ]; then
    mkdir -p "$HOME/.topstep-cli"
    print_status "Created config directory: ~/.topstep-cli"
fi

echo ""
echo "🧪 Installation Verification"
echo "---------------------------"

# Test basic imports
print_info "Testing Python imports..."
python -c "
import sys
try:
    import requests, click, pandas, numpy
    print('✅ All required modules imported successfully')
except ImportError as e:
    print(f'❌ Import error: {e}')
    sys.exit(1)
"

# Test CLI help (if available)
if [ -f "topstep-cli" ]; then
    print_info "Testing CLI functionality..."
    if ./topstep-cli --help &> /dev/null; then
        print_status "CLI help command works"
    else
        print_warning "CLI help command failed (this may be normal if not authenticated)"
    fi
fi

echo ""
echo "🎉 SETUP COMPLETE!"
echo "=================="
print_status "Topstep API CLI has been successfully installed!"

echo ""
echo "📋 Next Steps:"
echo "   1. Activate environment: ${BLUE}source $ACTIVATE_PATH${NC}"
echo "   2. Test CLI: ${BLUE}./topstep-cli --help${NC}"
echo "   3. Run interactive: ${BLUE}./topstep-interactive${NC}"
echo "   4. Authenticate: ${BLUE}./topstep-cli auth login-key -u YOUR_USERNAME -k YOUR_API_KEY${NC}"
echo ""

echo "📖 Documentation:"
echo "   - Main docs: ${BLUE}docs/README.md${NC}"
echo "   - Getting started: ${BLUE}docs/GETTING_STARTED.md${NC}"
echo "   - Troubleshooting: ${BLUE}docs/TROUBLESHOOTING.md${NC}"
echo ""

echo "🔧 Configuration:"
echo "   - Config files stored in: ${BLUE}~/.topstep-cli/${NC}"
echo "   - Example config: ${BLUE}config/config.example.json${NC}"
echo ""

echo "🚀 Quick Start:"
echo "   ${BLUE}source $ACTIVATE_PATH && ./topstep-interactive${NC}"

echo ""
print_status "Happy trading! 📈"
