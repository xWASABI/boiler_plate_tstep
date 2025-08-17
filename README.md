# Topstep API CLI

A comprehensive command-line interface for the Topstep trading API with both interactive and command-line modes.

## 🚀 Quick Start

```bash
# Run the automated setup
chmod +x scripts/setup.sh
./scripts/setup.sh

# Activate the environment
source venv/bin/activate

# Start the interactive CLI
./topstep-interactive

# Or use command-line mode
./topstep-cli --help
```

## 📁 Project Structure

```
topstep-api-cli/
├── src/topstep_cli/          # Main package source code
│   ├── api_client.py         # Core API client
│   ├── cli.py               # Command-line interface
│   ├── interactive.py       # Interactive menu system
│   └── __init__.py          # Package initialization
├── docs/                    # Documentation
│   ├── README.md           # Detailed documentation
│   ├── GETTING_STARTED.md  # Quick start guide
│   ├── TROUBLESHOOTING.md  # Common issues
│   └── BOILERPLATE_SUMMARY.md
├── config/                  # Configuration files
│   ├── config.example.json # Configuration template
│   └── topstep-swagger.json # API specification
├── scripts/                 # Setup and utility scripts
│   └── setup.sh            # Automated installation
├── topstep-cli             # CLI entry point
├── topstep-interactive     # Interactive entry point
├── setup.py               # Package setup
├── requirements.txt       # Python dependencies
└── venv/                  # Virtual environment (created by setup)
```

## 📚 Documentation

- **[Main Documentation](docs/README.md)** - Complete feature guide
- **[Getting Started](docs/GETTING_STARTED.md)** - Quick setup and usage
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[Boilerplate Summary](docs/BOILERPLATE_SUMMARY.md)** - Distribution overview

## 🎯 Features

- ✅ **Dual Interface**: Command-line + Interactive menu system
- ✅ **Complete API Coverage**: All Topstep endpoints implemented
- ✅ **User-Friendly**: Flexible date formats, timezone handling, formatted output
- ✅ **Secure**: Token-based authentication with automatic storage
- ✅ **Professional**: Clean code, comprehensive documentation, error handling

## 💻 Usage Examples

### Interactive Mode (Recommended for beginners)
```bash
./topstep-interactive
```

### Command Line Mode
```bash
# Login
./topstep-cli auth login-key -u username -k api_key

# Get historical data
./topstep-cli history bars -c "CON.F.US.MNQ.U25" --start-date "2025-08-14" --unit Hour --limit 5

# Search accounts
./topstep-cli account search --active-only
```

## 🔧 Requirements

- Python 3.7+
- Internet connection
- Topstep API credentials

## 🧹 Cleanup & Reset

To reset the project to its original clean state (remove virtual environment, cache files, etc.):

### Basic Cleanup
```bash
# Unix/Linux/macOS
./scripts/clean.sh

# Windows
scripts\clean.bat
scripts\clean.ps1  # PowerShell version
```

### Advanced Cleanup (Cross-platform Python script)
```bash
python3 scripts/clean_advanced.py
```

This removes:
- Virtual environment (`venv/`)
- Python cache files (`__pycache__/`, `*.pyc`)
- Authentication tokens and config files
- Log files and temporary files
- IDE configuration files
- Generated documentation

## 📝 License

This project is provided as-is for educational and development purposes.

---

🎉 **Ready to get started?** Check out the [Getting Started Guide](docs/GETTING_STARTED.md)!
