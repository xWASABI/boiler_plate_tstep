#!/usr/bin/env python3
"""
Advanced Clean Script - Reset project to pristine state
Handles cross-platform cleanup with detailed feedback
"""

import os
import sys
import shutil
import glob
import platform
from pathlib import Path

def print_header():
    """Print cleanup header"""
    print("\n" + "="*50)
    print("🧹 TOPSTEP CLI - ADVANCED CLEANUP")
    print("="*50)
    print("Platform:", platform.system())
    print("Python:", sys.version.split()[0])
    print("="*50)

def confirm_cleanup():
    """Get user confirmation"""
    print("\n⚠️  WARNING: This will permanently remove:")
    print("   • Virtual environment (venv/)")
    print("   • All cache files (__pycache__, *.pyc)")
    print("   • Authentication tokens")
    print("   • Log files and temporary files")
    print("   • Generated documentation")
    print("   • IDE configuration files")
    
    response = input("\n🤔 Continue with cleanup? (y/N): ").strip().lower()
    return response in ['y', 'yes']

def remove_path(path, description=""):
    """Safely remove a file or directory"""
    try:
        if os.path.exists(path):
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
            print(f"   ✅ {description or path}")
            return True
        else:
            print(f"   ℹ️  {description or path} (not found)")
            return False
    except Exception as e:
        print(f"   ⚠️  Failed to remove {description or path}: {e}")
        return False

def remove_pattern(pattern, description=""):
    """Remove files matching a pattern"""
    removed_count = 0
    for file_path in glob.glob(pattern, recursive=True):
        if remove_path(file_path):
            removed_count += 1
    
    if removed_count > 0:
        print(f"   ✅ {description}: {removed_count} files removed")
    else:
        print(f"   ℹ️  {description}: No files found")

def clean_python_cache():
    """Remove Python cache files"""
    print("\n🐍 Cleaning Python cache...")
    
    # Remove __pycache__ directories
    cache_dirs = list(Path('.').rglob('__pycache__'))
    for cache_dir in cache_dirs:
        remove_path(cache_dir, f"Cache directory: {cache_dir}")
    
    # Remove compiled Python files
    remove_pattern("**/*.pyc", "Compiled Python files")
    remove_pattern("**/*.pyo", "Optimized Python files")
    remove_pattern("**/*.pyd", "Python extension modules")
    
    # Remove egg-info directories
    egg_dirs = list(Path('.').rglob('*.egg-info'))
    for egg_dir in egg_dirs:
        remove_path(egg_dir, f"Egg info: {egg_dir}")
    
    # Remove build/dist directories
    remove_path("build", "Build directory")
    remove_path("dist", "Distribution directory")

def clean_virtual_environment():
    """Remove virtual environment"""
    print("\n🔧 Cleaning virtual environment...")
    remove_path("venv", "Virtual environment")
    remove_path("env", "Alternative virtual environment")
    remove_path(".venv", "Hidden virtual environment")

def clean_authentication():
    """Remove authentication files"""
    print("\n🔐 Cleaning authentication...")
    
    # User home directory auth files
    home_auth = Path.home() / ".topstep-cli"
    remove_path(home_auth, "User authentication directory")
    
    # Local config files (keep examples)
    remove_path("config/config.json", "Local configuration")
    
    # Token files
    remove_pattern("**/token.json", "Token files")
    remove_pattern("**/.token*", "Hidden token files")

def clean_logs_and_temp():
    """Remove log and temporary files"""
    print("\n📋 Cleaning logs and temporary files...")
    
    remove_pattern("**/*.log", "Log files")
    remove_pattern("**/*.out", "Output files")
    remove_pattern("**/*.tmp", "Temporary files")
    remove_pattern("**/*~", "Backup files")
    remove_pattern("**/*.bak", "Backup files")
    
    # OS-specific temp files
    if platform.system() == "Darwin":  # macOS
        remove_pattern("**/.DS_Store", "macOS metadata files")
    elif platform.system() == "Windows":
        remove_pattern("**/Thumbs.db", "Windows thumbnail cache")

def clean_ide_files():
    """Remove IDE and editor files"""
    print("\n💻 Cleaning IDE files...")
    
    remove_path(".vscode", "VS Code settings")
    remove_path(".idea", "IntelliJ/PyCharm settings")
    remove_pattern("**/*.swp", "Vim swap files")
    remove_pattern("**/*.swo", "Vim swap files")
    remove_pattern("**/.project", "Eclipse project files")
    remove_pattern("**/.pydevproject", "PyDev project files")

def clean_test_files():
    """Remove test and demo files"""
    print("\n🧪 Cleaning test files...")
    
    remove_pattern("test_*.py", "Test files")
    remove_pattern("demo_*.py", "Demo files")
    remove_pattern("*_test.py", "Test files")
    remove_pattern("example_*.py", "Example files")

def clean_generated_docs():
    """Remove generated documentation"""
    print("\n📚 Cleaning generated documentation...")
    
    generated_docs = [
        "CLEAN_BOILERPLATE_SUMMARY.md",
        "BACKTEST_FIX_SUMMARY.md", 
        "IMPLEMENTATION_SUMMARY.md",
        "TEST_RESULTS.md",
        "BUILD_LOG.md"
    ]
    
    for doc in generated_docs:
        remove_path(doc, f"Generated doc: {doc}")

def reset_permissions():
    """Reset file permissions"""
    print("\n🔧 Resetting permissions...")
    
    executables = ["topstep-cli", "topstep-interactive"]
    for exe in executables:
        if os.path.exists(exe):
            try:
                # Remove execute permission
                os.chmod(exe, 0o644)
                print(f"   ✅ Reset permissions: {exe}")
            except Exception as e:
                print(f"   ⚠️  Failed to reset permissions for {exe}: {e}")

def show_final_status():
    """Show final cleanup status"""
    print("\n" + "="*50)
    print("✅ CLEANUP COMPLETE!")
    print("="*50)
    
    # Show remaining important files
    important_files = [
        "README.md", "setup.py", "requirements.txt", 
        "src/", "docs/", "config/", "scripts/"
    ]
    
    print("\n📁 Remaining important files:")
    for item in important_files:
        if os.path.exists(item):
            if os.path.isdir(item):
                print(f"   📂 {item}/")
            else:
                print(f"   📄 {item}")
    
    # Calculate directory size
    try:
        total_size = sum(f.stat().st_size for f in Path('.').rglob('*') if f.is_file())
        size_mb = total_size / (1024 * 1024)
        print(f"\n📊 Current directory size: {size_mb:.2f} MB")
    except:
        print("\n📊 Unable to calculate directory size")
    
    print("\n🔄 To set up again:")
    if platform.system() == "Windows":
        print("   scripts\\setup.bat")
    else:
        print("   chmod +x scripts/setup.sh")
        print("   ./scripts/setup.sh")
    
    print("\n🎯 Project is ready for distribution!")

def main():
    """Main cleanup function"""
    print_header()
    
    if not confirm_cleanup():
        print("❌ Cleanup cancelled")
        return
    
    print("\n🚀 Starting comprehensive cleanup...")
    
    # Run all cleanup functions
    clean_virtual_environment()
    clean_python_cache()
    clean_authentication()
    clean_logs_and_temp()
    clean_ide_files()
    clean_test_files()
    clean_generated_docs()
    reset_permissions()
    
    show_final_status()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Cleanup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
