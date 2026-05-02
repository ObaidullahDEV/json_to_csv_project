#!/usr/bin/env python3
"""
Installation and setup verification script.
Checks that all dependencies are installed and basic functionality works.
"""

import sys
import importlib
from pathlib import Path

def check_module(module_name: str, package_name: str = None) -> bool:
    """Check if a module is installed."""
    try:
        importlib.import_module(package_name or module_name)
        print(f"[OK] {module_name}")
        return True
    except ImportError:
        print(f"[FAIL] {module_name} - NOT INSTALLED")
        return False

def check_file(file_path: str) -> bool:
    """Check if a file exists."""
    if Path(file_path).exists():
        print(f"[OK] {file_path}")
        return True
    else:
        print(f"[FAIL] {file_path} - NOT FOUND")
        return False

def main():
    """Run all verification checks."""
    print("=" * 60)
    print("JSON to Google Sheets - Installation Verification")
    print("=" * 60)

    all_ok = True

    print("\n[1] Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"[OK] Python {version.major}.{version.minor}.{version.micro}")
    else:
        print(f"[FAIL] Python {version.major}.{version.minor} - Requires 3.8+")
        all_ok = False

    print("\n[2] Checking required modules...")
    modules = [
        ("gspread", "gspread"),
        ("google-auth", "google.auth"),
        ("tenacity", "tenacity"),
        ("python-dotenv", "dotenv"),
    ]
    for display_name, import_name in modules:
        if not check_module(display_name, import_name):
            all_ok = False

    print("\n[3] Checking built-in modules...")
    builtin = ["json", "csv", "logging", "argparse", "pathlib"]
    for module in builtin:
        check_module(module)

    print("\n[4] Checking project files...")
    files = [
        "main.py",
        "config.py",
        "json_to_csv.py",
        "sheets_uploader.py",
        "requirements.txt",
        "README.md",
        "QUICKSTART.md",
    ]
    for file in files:
        if not check_file(file):
            all_ok = False

    print("\n[5] Checking example files...")
    examples = [
        "example_employees.json",
        "example_nested.json",
        "test_conversion.py",
        ".env.example",
    ]
    for file in examples:
        check_file(file)

    print("\n[6] Testing imports...")
    try:
        import config
        import json_to_csv
        import sheets_uploader
        print("[OK] All modules import successfully")
    except ImportError as e:
        print(f"[FAIL] Import error: {e}")
        all_ok = False

    print("\n[7] Testing basic functionality...")
    try:
        from json_to_csv import JSONValidator, CSVConverter

        # Test 1: Parse JSON
        test_json = '[{"id": 1, "name": "Test"}]'
        records = JSONValidator.validate_and_parse(test_json, "text")

        # Test 2: Convert to CSV
        converter = CSVConverter()
        csv_output = converter.convert_to_csv(records)

        if records and csv_output:
            print("[OK] JSON parsing and CSV conversion working")
        else:
            print("[FAIL] Function output invalid")
            all_ok = False
    except Exception as e:
        print(f"[FAIL] Functionality test failed: {e}")
        all_ok = False

    print("\n" + "=" * 60)
    if all_ok:
        print("[SUCCESS] ALL CHECKS PASSED - System is ready!")
        print("\nNext steps:")
        print("  1. Read QUICKSTART.md for a 5-minute setup")
        print("  2. Run: python test_conversion.py")
        print("  3. Set up Google credentials (see README.md)")
        print("  4. Run: python main.py --help")
        return 0
    else:
        print("[WARNING] SOME CHECKS FAILED - See above for details")
        print("\nTo fix:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Re-run this script to verify")
        return 1

if __name__ == "__main__":
    sys.exit(main())
