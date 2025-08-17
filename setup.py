#!/usr/bin/env python3
"""
Setup script for Topstep CLI
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "docs" / "README.md").read_text(encoding='utf-8')

setup(
    name="topstep-cli",
    version="1.0.0",
    author="Topstep CLI Team",
    author_email="support@example.com",
    description="Command-line interface for Topstep trading API",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/topstep-cli",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial :: Investment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    install_requires=[
        "click>=8.0.0",
        "requests>=2.25.0",
        "tabulate>=0.9.0",
        "pytz>=2021.1",
        "python-dateutil>=2.8.0",
        "pandas>=1.3.0",
        "numpy>=1.21.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.10",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.812",
        ],
        "plotting": [
            "matplotlib>=3.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "topstep-cli=topstep_cli.cli:main",
            "topstep-interactive=topstep_cli.interactive:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
