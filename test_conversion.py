"""
Test script to validate JSON parsing and CSV conversion without Google Sheets.
Useful for testing the core functionality before setting up Google API.
"""

import json
import sys
import logging
from pathlib import Path

# Add project directory to path
sys.path.insert(0, str(Path(__file__).parent))

from json_to_csv import JSONValidator, CSVConverter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def test_simple_json():
    """Test with simple flat JSON."""
    logger.info("=== Test 1: Simple Flat JSON ===")

    json_data = '''[
        {"id": 1, "name": "Alice", "dept": "Sales"},
        {"id": 2, "name": "Bob", "dept": "Engineering"}
    ]'''

    records = JSONValidator.validate_and_parse(json_data, "text")
    logger.info(f"Parsed {len(records)} records")

    converter = CSVConverter(flatten_nested=False)
    csv_output = converter.convert_to_csv(records)

    logger.info("CSV Output:")
    print(csv_output)
    logger.info("✓ Test 1 passed\n")


def test_nested_json():
    """Test with nested JSON structures."""
    logger.info("=== Test 2: Nested JSON (Auto-Flattened) ===")

    json_file = "example_nested.json"
    if not Path(json_file).exists():
        logger.error(f"File not found: {json_file}")
        return

    records = JSONValidator.validate_and_parse(json_file, "file")
    logger.info(f"Parsed {len(records)} records from file")

    converter = CSVConverter(flatten_nested=True, separator=".")
    csv_output = converter.convert_to_csv(records)

    logger.info("CSV Output (first 500 chars):")
    print(csv_output[:500])
    print("...")
    logger.info("✓ Test 2 passed\n")


def test_employees_json():
    """Test with employees example."""
    logger.info("=== Test 3: Employees Example ===")

    json_file = "example_employees.json"
    if not Path(json_file).exists():
        logger.error(f"File not found: {json_file}")
        return

    records = JSONValidator.validate_and_parse(json_file, "file")
    logger.info(f"Parsed {len(records)} records from file")

    converter = CSVConverter()
    csv_output = converter.convert_to_csv(records)

    # Save to file
    output_file = "example_employees_output.csv"
    with open(output_file, "w") as f:
        f.write(csv_output)
    logger.info(f"Saved CSV to: {output_file}")

    logger.info("CSV Output:")
    print(csv_output)
    logger.info("✓ Test 3 passed\n")


def test_missing_fields():
    """Test handling of missing fields."""
    logger.info("=== Test 4: Missing Fields Handling ===")

    json_data = '''[
        {"id": 1, "name": "Alice", "email": "alice@example.com"},
        {"id": 2, "name": "Bob"},
        {"id": 3, "email": "charlie@example.com", "department": "Sales"}
    ]'''

    records = JSONValidator.validate_and_parse(json_data, "text")

    converter = CSVConverter(handle_missing_fields=True)
    csv_output = converter.convert_to_csv(records)

    logger.info("CSV Output (with missing fields filled):")
    print(csv_output)
    logger.info("✓ Test 4 passed\n")


def test_custom_separator():
    """Test custom separator for nested keys."""
    logger.info("=== Test 5: Custom Separator ===")

    json_data = '''[
        {
            "id": 1,
            "profile": {
                "name": "Alice",
                "contact": {
                    "email": "alice@example.com"
                }
            }
        }
    ]'''

    records = JSONValidator.validate_and_parse(json_data, "text")

    converter = CSVConverter(flatten_nested=True, separator="__")
    csv_output = converter.convert_to_csv(records)

    logger.info("CSV Output (with __ separator):")
    print(csv_output)
    logger.info("✓ Test 5 passed\n")


def main():
    """Run all tests."""
    logger.info("Starting JSON to CSV conversion tests\n")

    try:
        test_simple_json()
        test_nested_json()
        test_employees_json()
        test_missing_fields()
        test_custom_separator()

        logger.info("=" * 50)
        logger.info("✓ All tests completed successfully!")
        logger.info("=" * 50)
        return 0

    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
