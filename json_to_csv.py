"""
JSON to CSV conversion utilities with support for nested structures.
"""

import csv
import io
import json
import logging
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)


class JSONValidator:
    """Validates JSON input format and structure."""

    @staticmethod
    def validate_and_parse(
        json_input: str, source_type: str = "text"
    ) -> List[Dict[str, Any]]:
        """
        Validate and parse JSON input.

        Args:
            json_input: JSON string or file path
            source_type: "text" for raw JSON, "file" for file path

        Returns:
            Parsed JSON as list of dictionaries

        Raises:
            ValueError: If JSON is invalid or not in expected format
            FileNotFoundError: If file doesn't exist
        """
        try:
            if source_type == "file":
                with open(json_input, "r", encoding="utf-8") as f:
                    data = json.load(f)
                logger.info(f"Successfully parsed JSON from file: {json_input}")
            else:
                data = json.loads(json_input)
                logger.info("Successfully parsed JSON from input text")

            # Ensure data is a list of dictionaries
            if isinstance(data, dict):
                data = [data]
            elif not isinstance(data, list):
                raise ValueError(
                    f"JSON must be a dictionary or list of dictionaries, got {type(data).__name__}"
                )

            if not data:
                raise ValueError("JSON data is empty")

            # Validate each record is a dict
            for i, record in enumerate(data):
                if not isinstance(record, dict):
                    raise ValueError(
                        f"Record {i} is not a dictionary: {type(record).__name__}"
                    )

            logger.info(f"Validated {len(data)} records")
            return data

        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format: {e}") from e
        except FileNotFoundError as e:
            raise FileNotFoundError(f"JSON file not found: {json_input}") from e


class JSONFlattener:
    """Flattens nested JSON structures."""

    def __init__(self, separator: str = "."):
        """
        Initialize flattener.

        Args:
            separator: String to use for separating nested keys
        """
        self.separator = separator

    def flatten(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Flatten a nested dictionary.

        Args:
            data: Dictionary to flatten

        Returns:
            Flattened dictionary with dot-notation keys
        """
        flattened = {}
        self._flatten_recursive(data, "", flattened)
        return flattened

    def _flatten_recursive(
        self,
        data: Any,
        parent_key: str,
        result: Dict[str, Any],
    ) -> None:
        """
        Recursively flatten nested structures.

        Args:
            data: Current data being processed
            parent_key: Key path prefix
            result: Result dictionary accumulator
        """
        if isinstance(data, dict):
            for key, value in data.items():
                new_key = (
                    f"{parent_key}{self.separator}{key}"
                    if parent_key
                    else key
                )
                self._flatten_recursive(value, new_key, result)
        elif isinstance(data, list):
            # Convert list to JSON string to preserve structure
            result[parent_key] = json.dumps(data)
        else:
            result[parent_key] = data

    def flatten_records(
        self, records: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Flatten multiple records.

        Args:
            records: List of dictionaries to flatten

        Returns:
            List of flattened dictionaries
        """
        return [self.flatten(record) for record in records]


class CSVConverter:
    """Converts JSON data to CSV format."""

    def __init__(
        self,
        flatten_nested: bool = True,
        separator: str = ".",
        handle_missing_fields: bool = True,
    ):
        """
        Initialize CSV converter.

        Args:
            flatten_nested: Whether to flatten nested structures
            separator: Separator for nested keys
            handle_missing_fields: Whether to fill missing fields
        """
        self.flatten_nested = flatten_nested
        self.separator = separator
        self.handle_missing_fields = handle_missing_fields
        self.flattener = JSONFlattener(separator)

    def get_all_keys(self, records: List[Dict[str, Any]]) -> List[str]:
        """
        Get all unique keys from all records.

        Args:
            records: List of records

        Returns:
            Sorted list of all unique keys
        """
        all_keys: Set[str] = set()
        for record in records:
            if self.flatten_nested and isinstance(record, dict):
                flattened = self.flattener.flatten(record)
                all_keys.update(flattened.keys())
            else:
                all_keys.update(record.keys())
        return sorted(list(all_keys))

    def convert_to_csv(
        self, records: List[Dict[str, Any]], include_headers: bool = True
    ) -> str:
        """
        Convert JSON records to CSV format.

        Args:
            records: List of dictionaries to convert
            include_headers: Whether to include header row

        Returns:
            CSV formatted string
        """
        if not records:
            logger.warning("No records to convert")
            return ""

        # Flatten records if needed
        if self.flatten_nested:
            processed_records = self.flattener.flatten_records(records)
        else:
            processed_records = records

        # Get all unique keys
        fieldnames = self.get_all_keys(processed_records)
        logger.info(f"Found {len(fieldnames)} columns: {fieldnames}")

        # Handle missing fields
        if self.handle_missing_fields:
            for record in processed_records:
                for key in fieldnames:
                    if key not in record:
                        record[key] = ""

        # Generate CSV
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fieldnames)

        if include_headers:
            writer.writeheader()

        writer.writerows(processed_records)
        csv_content = output.getvalue()
        logger.info(f"Generated CSV with {len(processed_records)} rows")

        return csv_content

    def save_csv_file(
        self,
        records: List[Dict[str, Any]],
        output_path: str,
        include_headers: bool = True,
    ) -> str:
        """
        Save CSV to file.

        Args:
            records: List of dictionaries to convert
            output_path: Path to save CSV file
            include_headers: Whether to include header row

        Returns:
            Path to saved file
        """
        csv_content = self.convert_to_csv(records, include_headers)

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            f.write(csv_content)

        logger.info(f"Saved CSV file: {output_path}")
        return output_path
