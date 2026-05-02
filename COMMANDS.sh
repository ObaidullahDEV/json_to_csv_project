#!/bin/bash
# Quick start commands for JSON to Google Sheets converter
# Copy and paste these commands one at a time

# Step 1: Install dependencies
pip install -r requirements.txt

# Step 2: Verify installation
python verify_setup.py

# Step 3: Run test suite
python test_conversion.py

# Step 4: Test JSON to CSV conversion (no upload)
python main.py --input example_employees.json --output my_output.csv --no-upload

# Step 5: View the converted CSV
cat my_output.csv

# Step 6: Get help with all options
python main.py --help

# Step 7: Convert nested JSON with custom separator
python main.py --input example_nested.json --output nested_output.csv --no-upload --separator "__"

# Step 8: After setting up Google Sheets credentials (see README.md)
# Uncomment and run this to upload to Google Sheets:
# python main.py --input example_employees.json --sheet "My Data Spreadsheet"

# Additional useful commands:

# Debug mode for troubleshooting
# python main.py --input data.json --sheet "Test" --log-level DEBUG

# Clear existing sheet before uploading
# python main.py --input data.json --sheet "Data" --clear

# Check status (on Windows)
# type my_output.csv
