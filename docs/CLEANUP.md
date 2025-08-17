# 🧹 Cleanup & Reset Guide

This guide explains how to reset the Topstep CLI project to its original clean state, removing all generated files and configurations.

## 📋 What Gets Cleaned

### 🔧 Development Files
- **Virtual Environment**: `venv/`, `env/`, `.venv/`
- **Python Cache**: `__pycache__/`, `*.pyc`, `*.pyo`, `*.pyd`
- **Build Artifacts**: `build/`, `dist/`, `*.egg-info/`

### 🔐 Authentication & Config
- **User Auth Directory**: `~/.topstep-cli/`
- **Local Config**: `config/config.json`
- **Token Files**: `**/token.json`, `**/.token*`

### 📋 Logs & Temporary Files
- **Log Files**: `*.log`, `*.out`
- **Temporary Files**: `*.tmp`, `*~`, `*.bak`
- **OS Files**: `.DS_Store` (macOS), `Thumbs.db` (Windows)

### 💻 IDE & Editor Files
- **VS Code**: `.vscode/`
- **IntelliJ/PyCharm**: `.idea/`
- **Vim**: `*.swp`, `*.swo`
- **Eclipse**: `.project`, `.pydevproject`

### 🧪 Test & Demo Files
- **Test Files**: `test_*.py`, `*_test.py`
- **Demo Files**: `demo_*.py`, `example_*.py`

### 📚 Generated Documentation
- `CLEAN_BOILERPLATE_SUMMARY.md`
- `BACKTEST_FIX_SUMMARY.md`
- `IMPLEMENTATION_SUMMARY.md`
- `TEST_RESULTS.md`
- `BUILD_LOG.md`

## 🚀 Cleanup Options

### 1. Basic Cleanup (Shell Script)

**Unix/Linux/macOS:**
```bash
chmod +x scripts/clean.sh
./scripts/clean.sh
```

**Windows (Batch):**
```cmd
scripts\clean.bat
```

**Windows (PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\scripts\clean.ps1
```

**Features:**
- ✅ Simple and fast
- ✅ Platform-specific optimizations
- ✅ Interactive confirmation
- ✅ Color-coded output

### 2. Advanced Cleanup (Python Script)

```bash
python3 scripts/clean_advanced.py
```

**Features:**
- ✅ Cross-platform compatibility
- ✅ Detailed progress reporting
- ✅ Error handling and recovery
- ✅ File size calculation
- ✅ Smart pattern matching

### 3. Force Cleanup (No Confirmation)

**PowerShell with Force flag:**
```powershell
.\scripts\clean.ps1 -Force
```

**Python with automatic "yes":**
```bash
echo "y" | python3 scripts/clean_advanced.py
```

## ⚡ Quick Commands

### Complete Reset Workflow
```bash
# 1. Clean everything
./scripts/clean.sh

# 2. Verify clean state
ls -la

# 3. Set up fresh installation
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Distribution Preparation
```bash
# Clean for distribution
./scripts/clean.sh

# Remove any remaining personal files
git status  # Check for untracked files
git clean -fd  # Remove untracked files (optional)

# Package for distribution
tar -czf topstep-cli-clean.tar.gz .
```

## 🔍 Verification

### Check Clean State
```bash
# Verify no virtual environment
ls -la | grep venv

# Verify no Python cache
find . -name "__pycache__" -type d

# Check authentication files
ls ~/.topstep-cli/ 2>/dev/null || echo "No auth files"

# Verify file count
find . -type f | wc -l
```

### Expected Clean State Files
```
├── README.md
├── setup.py
├── requirements.txt
├── topstep-cli                 # (not executable after clean)
├── topstep-interactive        # (not executable after clean)
├── .gitignore
├── src/
│   └── topstep_cli/
├── docs/
├── config/
│   ├── config.example.json
│   └── topstep-swagger.json
├── scripts/
│   ├── setup.sh
│   ├── setup.bat
│   ├── setup.ps1
│   ├── clean.sh
│   ├── clean.bat
│   ├── clean.ps1
│   └── clean_advanced.py
└── examples/
```

## 🚨 Troubleshooting

### Permission Errors
```bash
# macOS/Linux: Fix permissions
sudo chown -R $(whoami) .
chmod +x scripts/clean.sh

# Windows: Run as Administrator
# Right-click PowerShell -> "Run as Administrator"
```

### Stubborn Files
```bash
# Force remove with Python
python3 -c "import shutil; shutil.rmtree('venv', ignore_errors=True)"

# Nuclear option (Git repository)
git clean -fdx  # Removes ALL untracked files
```

### Partial Cleanup
```bash
# Just remove virtual environment
rm -rf venv/

# Just clear Python cache
find . -name "__pycache__" -exec rm -rf {} +

# Just clear auth files
rm -rf ~/.topstep-cli/
```

## 📊 Before & After

### Before Cleanup (Typical Development State)
```
Directory Size: ~150-300 MB
Files: 5000+ files
Virtual Environment: 2000+ packages
Cache Files: 500+ files
```

### After Cleanup (Clean Distribution State)
```
Directory Size: ~5-15 MB
Files: 50-100 files
Virtual Environment: None
Cache Files: None
```

## ✅ Best Practices

1. **Always backup important data** before running cleanup
2. **Commit your work to Git** before cleaning
3. **Test the clean state** by running a fresh setup
4. **Document any custom modifications** before cleaning
5. **Use version control** to track changes

## 🎯 Use Cases

### For Developers
- **Reset after experiments**: Clean slate for new features
- **Debug environment issues**: Eliminate cache conflicts
- **Prepare for deployment**: Ensure clean build state

### For Distribution
- **Create boilerplate**: Remove personal/development files
- **Reduce package size**: Eliminate unnecessary files
- **Ensure privacy**: Remove authentication data

### For Users
- **Troubleshoot issues**: Reset to known good state
- **Free up disk space**: Remove large virtual environments
- **Start fresh**: Clean installation without reinstalling
