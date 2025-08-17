# 🚀 Installation Guide

This guide will help you install and set up the Topstep API CLI on any system.

## 📋 System Requirements

- **Python 3.7+** (Python 3.8+ recommended)
- **pip** (Python package installer)
- **Internet connection** for package downloads
- **Topstep API credentials** (username/password or API key)

## 🔧 Quick Setup (Recommended)

### For macOS/Linux:
```bash
# Clone or download the project
cd topstep-api-cli

# Run the automated setup script
chmod +x scripts/setup.sh
./scripts/setup.sh

# Activate the environment and start
source venv/bin/activate
./topstep-interactive
```

### For Windows (Command Prompt):
```cmd
# Clone or download the project
cd topstep-api-cli

# Run the automated setup script
scripts\setup.bat
```

### For Windows (PowerShell):
```powershell
# Clone or download the project
cd topstep-api-cli

# Enable script execution (if needed)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run the automated setup script
.\scripts\setup.ps1
```

## 📦 Manual Installation

If the automated scripts don't work, follow these manual steps:

### Step 1: Verify Python Installation
```bash
python3 --version  # Should be 3.7+
pip3 --version     # Should be available
```

### Step 2: Create Virtual Environment
```bash
python3 -m venv venv

# Activate on macOS/Linux:
source venv/bin/activate

# Activate on Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install --upgrade pip
pip install wheel
pip install -r requirements.txt
```

### Step 4: Install Package (Optional)
```bash
pip install -e .
```

### Step 5: Make Scripts Executable (macOS/Linux)
```bash
chmod +x topstep-cli
chmod +x topstep-interactive
```

## 🧪 Verify Installation

### Test 1: Check Python Imports
```bash
python -c "import requests, click, pandas, numpy; print('✅ All imports successful')"
```

### Test 2: Test CLI Help
```bash
./topstep-cli --help
# or
python src/topstep_cli/cli.py --help
```

### Test 3: Test Interactive Mode
```bash
./topstep-interactive
# or  
python src/topstep_cli/interactive.py
```

## 🔐 First Time Setup

### Authentication
You'll need Topstep API credentials. Choose one method:

#### Method 1: API Key (Recommended)
```bash
./topstep-cli auth login-key -u YOUR_USERNAME -k YOUR_API_KEY
```

#### Method 2: Username/Password
```bash
./topstep-cli auth login -u YOUR_USERNAME -p YOUR_PASSWORD
```

### Verify Authentication
```bash
./topstep-cli auth status
```

## 🎯 Quick Start Commands

### Interactive Mode (Beginner-Friendly)
```bash
./topstep-interactive
```

### Command Line Examples
```bash
# Get account info
./topstep-cli account search --active-only

# Get historical data
./topstep-cli history bars -c "CON.F.US.MNQ.U25" --start-date "2025-08-14" --unit Hour --limit 10

# Run backtest
./topstep-cli backtest run --symbol "CON.F.US.MNQ.U25" --start-date "2025-08-14"

# Quick test with sample data
./topstep-cli backtest quick-test
```

## 🛠️ Troubleshooting

### Common Issues

#### "Python not found"
- **macOS**: `brew install python3`
- **Windows**: Download from [python.org](https://www.python.org/downloads/)
- **Linux**: `sudo apt-get install python3 python3-pip python3-venv`

#### "Permission denied" (macOS/Linux)
```bash
chmod +x scripts/setup.sh
chmod +x topstep-cli
chmod +x topstep-interactive
```

#### "Module not found" errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

#### "Cannot import pandas/numpy"
```bash
# Install with specific versions
pip install pandas>=1.5.0 numpy>=1.21.0
```

#### Virtual environment issues
```bash
# Remove and recreate
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Getting Help

1. **Check logs**: Look for error messages in terminal output
2. **Verify environment**: Make sure virtual environment is activated
3. **Check docs**: See `docs/` folder for detailed documentation
4. **Test components**: Use the verification commands above

### Environment Variables

The CLI uses these locations for configuration:
- **Config directory**: `~/.topstep-cli/`
- **Token storage**: `~/.topstep-cli/token.json`
- **Example config**: `config/config.example.json`

## 📚 Next Steps

After successful installation:

1. **📖 Read Documentation**: Check `docs/README.md` for feature details
2. **🎓 Try Examples**: See `examples/` folder for usage examples  
3. **🧪 Run Tests**: Use `./topstep-cli backtest quick-test` for demo
4. **🚀 Start Trading**: Begin with `./topstep-interactive` for guided experience

## 🆘 Support

If you encounter issues:
- Check `docs/TROUBLESHOOTING.md` for detailed solutions
- Verify your Python and pip versions meet requirements
- Ensure you have a stable internet connection for package downloads
- Make sure your Topstep API credentials are valid

---

**Happy Trading! 📈**
