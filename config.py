"""
Configuration management for JSON to Google Sheets application.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import dotenv


@dataclass
class GoogleSheetsConfig:
    """Google Sheets API configuration."""

    credentials_path: str
    spreadsheet_name: str
    sheet_name: str = "Sheet1"
    clear_existing: bool = False
    batch_size: int = 1000

    def validate(self) -> None:
        """Validate that credentials file exists."""
        if not os.path.exists(self.credentials_path):
            raise FileNotFoundError(
                f"Credentials file not found: {self.credentials_path}"
            )


@dataclass
class CSVConversionConfig:
    """CSV conversion configuration."""

    flatten_nested: bool = True
    nested_separator: str = "."
    handle_missing_fields: bool = True
    include_headers: bool = True


@dataclass
class AppConfig:
    """Main application configuration."""

    sheets: GoogleSheetsConfig
    csv: CSVConversionConfig
    log_level: str = "INFO"
    max_file_size_mb: int = 100
    retry_attempts: int = 3
    retry_delay_seconds: float = 1.0

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Create configuration from environment variables and .env file."""
        dotenv.load_dotenv()

        sheets_config = GoogleSheetsConfig(
            credentials_path=os.getenv(
                "GOOGLE_CREDENTIALS_PATH",
                "credentials.json"
            ),
            spreadsheet_name=os.getenv(
                "SPREADSHEET_NAME",
                "JSON to Sheets"
            ),
            sheet_name=os.getenv("SHEET_NAME", "Sheet1"),
            clear_existing=os.getenv("CLEAR_EXISTING", "false").lower() == "true",
            batch_size=int(os.getenv("BATCH_SIZE", "1000")),
        )

        csv_config = CSVConversionConfig(
            flatten_nested=os.getenv("FLATTEN_NESTED", "true").lower() == "true",
            nested_separator=os.getenv("NESTED_SEPARATOR", "."),
            handle_missing_fields=os.getenv(
                "HANDLE_MISSING_FIELDS", "true"
            ).lower() == "true",
            include_headers=os.getenv("INCLUDE_HEADERS", "true").lower() == "true",
        )

        return cls(
            sheets=sheets_config,
            csv=csv_config,
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            max_file_size_mb=int(os.getenv("MAX_FILE_SIZE_MB", "100")),
            retry_attempts=int(os.getenv("RETRY_ATTEMPTS", "3")),
            retry_delay_seconds=float(os.getenv("RETRY_DELAY_SECONDS", "1.0")),
        )


def get_config(
    credentials_path: Optional[str] = None,
    spreadsheet_name: Optional[str] = None,
    sheet_name: Optional[str] = None,
    clear_existing: Optional[bool] = None,
) -> AppConfig:
    """
    Get application configuration.

    Command-line arguments override environment variables.

    Args:
        credentials_path: Path to Google credentials JSON file
        spreadsheet_name: Target spreadsheet name
        sheet_name: Target sheet name
        clear_existing: Whether to clear existing sheet data

    Returns:
        AppConfig instance with merged settings
    """
    config = AppConfig.from_env()

    if credentials_path:
        config.sheets.credentials_path = credentials_path
    if spreadsheet_name:
        config.sheets.spreadsheet_name = spreadsheet_name
    if sheet_name:
        config.sheets.sheet_name = sheet_name
    if clear_existing is not None:
        config.sheets.clear_existing = clear_existing

    return config
