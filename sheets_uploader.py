"""
Google Sheets uploader with retry logic and batch updates.
"""

import csv
import io
import json
import logging
from typing import List, Optional

import gspread
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
)

logger = logging.getLogger(__name__)


class SheetsAuthenticator:
    """Handles Google Sheets API authentication."""

    @staticmethod
    def authenticate(credentials_path: str) -> gspread.Client:
        """
        Authenticate using service account credentials.

        Args:
            credentials_path: Path to service account credentials JSON

        Returns:
            Authenticated gspread client

        Raises:
            FileNotFoundError: If credentials file doesn't exist
            ValueError: If credentials are invalid
        """
        try:
            # Use gspread's built-in service account authentication
            client = gspread.service_account(filename=credentials_path)
            logger.info(f"Successfully authenticated with {credentials_path}")
            return client
        except FileNotFoundError as e:
            raise FileNotFoundError(
                f"Credentials file not found: {credentials_path}"
            ) from e
        except json.JSONDecodeError as e:
            raise ValueError(
                f"Credentials file is not valid JSON: {e}"
            ) from e
        except Exception as e:
            raise ValueError(
                f"Failed to authenticate with credentials: {e}"
            ) from e


class SheetsUploader:
    """Uploads data to Google Sheets with retry logic and batch updates."""

    def __init__(
        self,
        credentials_path: str,
        retry_attempts: int = 3,
        retry_delay_seconds: float = 1.0,
    ):
        """
        Initialize uploader.

        Args:
            credentials_path: Path to service account credentials
            retry_attempts: Number of retry attempts
            retry_delay_seconds: Initial delay between retries
        """
        self.client = SheetsAuthenticator.authenticate(credentials_path)
        self.retry_attempts = retry_attempts
        self.retry_delay_seconds = retry_delay_seconds

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def _api_call_with_retry(self, func, *args, **kwargs):
        """
        Execute API call with exponential backoff retry.

        Args:
            func: Function to call
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Function result
        """
        return func(*args, **kwargs)

    def get_or_create_spreadsheet(
        self, spreadsheet_name: str
    ) -> gspread.Spreadsheet:
        """
        Get existing spreadsheet or create new one.

        Args:
            spreadsheet_name: Name of the spreadsheet

        Returns:
            Spreadsheet object

        Raises:
            Exception: If creation fails after retries
        """
        try:
            logger.info(f"Searching for spreadsheet: {spreadsheet_name}")
            spreadsheet = self._api_call_with_retry(
                self.client.open, spreadsheet_name
            )
            logger.info(f"Found existing spreadsheet: {spreadsheet_name}")
            return spreadsheet
        except gspread.SpreadsheetNotFound:
            logger.info(f"Spreadsheet not found, creating: {spreadsheet_name}")
            spreadsheet = self._api_call_with_retry(
                self.client.create, spreadsheet_name
            )
            logger.info(f"Created new spreadsheet: {spreadsheet_name}")
            return spreadsheet

    def get_or_create_worksheet(
        self, spreadsheet: gspread.Spreadsheet, sheet_name: str
    ) -> gspread.Worksheet:
        """
        Get existing worksheet or create new one.

        Args:
            spreadsheet: Spreadsheet object
            sheet_name: Name of the worksheet

        Returns:
            Worksheet object
        """
        try:
            logger.info(f"Searching for worksheet: {sheet_name}")
            worksheet = spreadsheet.worksheet(sheet_name)
            logger.info(f"Found existing worksheet: {sheet_name}")
            return worksheet
        except gspread.WorksheetNotFound:
            logger.info(f"Worksheet not found, creating: {sheet_name}")
            worksheet = spreadsheet.add_worksheet(title=sheet_name, rows=1, cols=1)
            logger.info(f"Created new worksheet: {sheet_name}")
            return worksheet

    def clear_worksheet(self, worksheet: gspread.Worksheet) -> None:
        """
        Clear all content from worksheet.

        Args:
            worksheet: Worksheet to clear
        """
        logger.info(f"Clearing worksheet: {worksheet.title}")
        self._api_call_with_retry(worksheet.clear)
        logger.info("Worksheet cleared successfully")

    def upload_csv_data(
        self,
        csv_content: str,
        spreadsheet_name: str,
        sheet_name: str,
        clear_existing: bool = False,
    ) -> None:
        """
        Upload CSV data to Google Sheets.

        Parses CSV and uploads data in batches using batch_update for
        better performance.

        Args:
            csv_content: CSV string content
            spreadsheet_name: Target spreadsheet name
            sheet_name: Target worksheet name
            clear_existing: Whether to clear existing data first

        Raises:
            ValueError: If CSV is invalid or upload fails
        """
        try:
            # Parse CSV content
            csv_reader = csv.reader(io.StringIO(csv_content))
            rows = list(csv_reader)

            if not rows:
                raise ValueError("No data in CSV")

            logger.info(f"Parsed {len(rows)} rows from CSV")

            # Get or create spreadsheet and worksheet
            spreadsheet = self.get_or_create_spreadsheet(spreadsheet_name)
            worksheet = self.get_or_create_worksheet(spreadsheet, sheet_name)

            # Clear if requested
            if clear_existing:
                self.clear_worksheet(worksheet)

            # Extend worksheet if needed
            required_rows = len(rows)
            required_cols = max(len(row) for row in rows) if rows else 1

            if worksheet.row_count < required_rows:
                logger.info(
                    f"Extending worksheet rows from {worksheet.row_count} "
                    f"to {required_rows}"
                )
                self._api_call_with_retry(
                    worksheet.resize, rows=required_rows
                )

            if worksheet.col_count < required_cols:
                logger.info(
                    f"Extending worksheet columns from {worksheet.col_count} "
                    f"to {required_cols}"
                )
                self._api_call_with_retry(
                    worksheet.resize, cols=required_cols
                )

            # Upload data using batch_update for efficiency
            logger.info(
                f"Uploading {len(rows)} rows to {spreadsheet_name}/{sheet_name}"
            )
            self._api_call_with_retry(
                worksheet.update, rows, raw=False
            )
            logger.info("Data uploaded successfully to Google Sheets")

        except Exception as e:
            logger.error(f"Failed to upload to Google Sheets: {e}")
            raise

    def upload_csv_file(
        self,
        csv_file_path: str,
        spreadsheet_name: str,
        sheet_name: str,
        clear_existing: bool = False,
    ) -> None:
        """
        Upload CSV from file to Google Sheets.

        Args:
            csv_file_path: Path to CSV file
            spreadsheet_name: Target spreadsheet name
            sheet_name: Target worksheet name
            clear_existing: Whether to clear existing data

        Raises:
            FileNotFoundError: If CSV file doesn't exist
        """
        try:
            with open(csv_file_path, "r", encoding="utf-8") as f:
                csv_content = f.read()
            logger.info(f"Read CSV file: {csv_file_path}")
            self.upload_csv_data(
                csv_content, spreadsheet_name, sheet_name, clear_existing
            )
        except FileNotFoundError as e:
            raise FileNotFoundError(f"CSV file not found: {csv_file_path}") from e
