# Project Structure - Topstep API CLI

## 📁 Professional Folder Structure

```
topstep-api-cli/
├── README.md                    # Project overview and quick start
├── setup.py                    # Package installation configuration
├── requirements.txt             # Python dependencies
├── topstep-cli                 # Command-line interface entry point
├── topstep-interactive         # Interactive CLI entry point
│
├── src/                        # Source code package
│   └── topstep_cli/
│       ├── __init__.py         # Package initialization
│       ├── api_client.py       # Core API client library
│       ├── cli.py             # Command-line interface implementation
│       └── interactive.py     # Interactive menu system
│
├── docs/                       # Documentation
│   ├── README.md              # Complete user documentation
│   ├── GETTING_STARTED.md     # Quick start guide
│   ├── TROUBLESHOOTING.md     # Common issues and solutions
│   └── BOILERPLATE_SUMMARY.md # Distribution overview
│
├── config/                     # Configuration files
│   ├── config.example.json    # Configuration template
│   └── topstep-swagger.json   # API specification
│
├── scripts/                    # Utility scripts
│   └── setup.sh              # Automated installation script
│
└── venv/                      # Virtual environment (created by setup)
    └── ... (Python packages)
```

## 🏗️ Architecture Overview

### **Core Components**

1. **`src/topstep_cli/api_client.py`**
   - Pure API client with no CLI dependencies
   - Handles authentication, token management
   - Makes HTTP requests to Topstep API
   - Reusable in other projects

2. **`src/topstep_cli/cli.py`**
   - Click-based command-line interface
   - Argument parsing and validation
   - Professional CLI with help system
   - Structured command groups

3. **`src/topstep_cli/interactive.py`**
   - Menu-driven interactive interface
   - User-friendly for beginners
   - Guided workflows and prompts
   - Error handling and validation

### **Entry Points**

- **`topstep-cli`** - Direct command execution
- **`topstep-interactive`** - Menu-driven interface

### **Configuration**

- **`config/config.example.json`** - Template configuration
- **`config/topstep-swagger.json`** - API specification
- User configs stored in `~/.topstep-cli/`

### **Setup & Distribution**

- **`scripts/setup.sh`** - One-command installation
- **`setup.py`** - Python package configuration
- **`requirements.txt`** - Dependency management

## 🎯 Benefits of This Structure

### **Professional Standards**
- ✅ Follows Python packaging conventions
- ✅ Clear separation of concerns
- ✅ Reusable components
- ✅ Easy to maintain and extend

### **Distribution Ready**
- ✅ Can be packaged as Python wheel
- ✅ Installable via pip
- ✅ Clean entry points
- ✅ Proper documentation structure

### **Developer Friendly**
- ✅ Easy to find components
- ✅ Clear import paths
- ✅ Modular design
- ✅ Professional setup process

### **User Experience**
- ✅ Simple installation (`./scripts/setup.sh`)
- ✅ Multiple interfaces (CLI + Interactive)
- ✅ Comprehensive documentation
- ✅ Easy troubleshooting

## 🚀 Usage Patterns

### **Development**
```bash
# Setup development environment
./scripts/setup.sh
source venv/bin/activate

# Work with the code
python -m topstep_cli.cli --help
python -m topstep_cli.interactive
```

### **Distribution**
```bash
# Package for distribution
python setup.py sdist bdist_wheel

# Install from package
pip install dist/topstep-cli-1.0.0-py3-none-any.whl
```

### **End User**
```bash
# Simple setup
./scripts/setup.sh

# Use the tools
./topstep-cli --help
./topstep-interactive
```

This structure is production-ready and follows industry best practices for Python CLI applications.
