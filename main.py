"""
Main entry point with CLI interface for JSON to Google Sheets conversion.
"""

import argparse
import logging
import sys
from pathlib import Path

from config import get_config
from json_to_csv import CSVConverter, JSONValidator
from sheets_uploader import SheetsUploader


def setup_logging(log_level: str) -> None:
    """
    Set up logging configuration.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


def validate_file_size(file_path: str, max_size_mb: int) -> None:
    """
    Validate file size before processing.

    Args:
        file_path: Path to file
        max_size_mb: Maximum allowed size in MB

    Raises:
        ValueError: If file exceeds maximum size
    """
    file_size_mb = Path(file_path).stat().st_size / (1024 * 1024)
    if file_size_mb > max_size_mb:
        raise ValueError(
            f"File size ({file_size_mb:.2f}MB) exceeds limit ({max_size_mb}MB)"
        )


def main() -> int:
    """
    Main CLI entry point.

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    parser = argparse.ArgumentParser(
        description="Convert JSON to CSV and upload to Google Sheets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert local JSON file and upload:
  python main.py --input data.json --sheet "My Spreadsheet"

  # Input raw JSON text:
  python main.py --input '{"name": "John", "age": 30}' --sheet "Data"

  # Specify custom credentials and sheet name:
  python main.py --input data.json --sheet "Target" \\
    --sheet-name "CustomSheet" --credentials creds.json

  # Save CSV without uploading:
  python main.py --input data.json --output data.csv --no-upload

  # Clear existing sheet before upload:
  python main.py --input data.json --sheet "Data" --clear
        """,
    )

    # Input arguments
    input_group = parser.add_argument_group("Input Options")
    input_group.add_argument(
        "--input",
        required=True,
        help="JSON input (file path or raw JSON text)",
    )
    input_group.add_argument(
        "--input-type",
        choices=["auto", "file", "text"],
        default="auto",
        help="Input type detection (default: auto)",
    )

    # Output arguments
    output_group = parser.add_argument_group("Output Options")
    output_group.add_argument(
        "--output",
        help="Path to save CSV file locally (optional)",
    )
    output_group.add_argument(
        "--no-upload",
        action="store_true",
        help="Skip uploading to Google Sheets",
    )

    # Google Sheets arguments
    sheets_group = parser.add_argument_group("Google Sheets Options")
    sheets_group.add_argument(
        "--sheet",
        help="Target spreadsheet name (overrides SPREADSHEET_NAME env var)",
    )
    sheets_group.add_argument(
        "--sheet-name",
        help="Target worksheet name (default: Sheet1)",
    )
    sheets_group.add_argument(
        "--credentials",
        help="Path to service account credentials JSON "
        "(default: credentials.json)",
    )
    sheets_group.add_argument(
        "--clear",
        action="store_true",
        help="Clear existing sheet before uploading",
    )

    # Conversion arguments
    conv_group = parser.add_argument_group("Conversion Options")
    conv_group.add_argument(
        "--no-flatten",
        action="store_true",
        help="Don't flatten nested JSON structures",
    )
    conv_group.add_argument(
        "--separator",
        default=".",
        help="Separator for nested keys (default: .)",
    )

    # Logging arguments
    log_group = parser.add_argument_group("Logging Options")
    log_group.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level (default: INFO)",
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)

    logger.info("Starting JSON to Google Sheets conversion")

    try:
        # Load configuration
        config = get_config(
            credentials_path=args.credentials,
            spreadsheet_name=args.sheet,
            sheet_name=args.sheet_name,
            clear_existing=args.clear,
        )
        config.csv.flatten_nested = not args.no_flatten
        config.csv.nested_separator = args.separator
        config.log_level = args.log_level

        logger.info(f"Configuration: {config}")

        # Detect input type if auto
        if args.input_type == "auto":
            input_type = "file" if Path(args.input).exists() else "text"
            logger.info(f"Auto-detected input type: {input_type}")
        else:
            input_type = args.input_type

        # Validate file size if input is a file
        if input_type == "file":
            validate_file_size(args.input, config.max_file_size_mb)
            logger.info(f"File size validation passed")

        # Step 1: Parse and validate JSON
        logger.info("Step 1: Parsing and validating JSON")
        records = JSONValidator.validate_and_parse(args.input, input_type)
        logger.info(f"✓ Successfully parsed {len(records)} records")

        # Step 2: Convert to CSV
        logger.info("Step 2: Converting JSON to CSV")
        converter = CSVConverter(
            flatten_nested=config.csv.flatten_nested,
            separator=config.csv.nested_separator,
            handle_missing_fields=config.csv.handle_missing_fields,
        )
        csv_content = converter.convert_to_csv(
            records, include_headers=config.csv.include_headers
        )
        logger.info(f"✓ Converted to CSV ({len(csv_content)} bytes)")

        # Save CSV file if requested
        if args.output:
            converter.save_csv_file(
                records,
                args.output,
                include_headers=config.csv.include_headers,
            )
            logger.info(f"✓ Saved CSV to {args.output}")

        # Step 3: Upload to Google Sheets
        if not args.no_upload:
            logger.info("Step 3: Uploading to Google Sheets")

            # Validate credentials before attempting upload
            config.sheets.validate()

            uploader = SheetsUploader(
                credentials_path=config.sheets.credentials_path,
                retry_attempts=config.retry_attempts,
                retry_delay_seconds=config.retry_delay_seconds,
            )

            uploader.upload_csv_data(
                csv_content=csv_content,
                spreadsheet_name=config.sheets.spreadsheet_name,
                sheet_name=config.sheets.sheet_name,
                clear_existing=config.sheets.clear_existing,
            )
            logger.info(
                f"✓ Successfully uploaded to {config.sheets.spreadsheet_name}/"
                f"{config.sheets.sheet_name}"
            )

        logger.info("✓ All tasks completed successfully!")
        return 0

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        return 1
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
