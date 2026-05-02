# JSON to Google Sheets Converter

A production-ready Python application that converts JSON data to CSV format and uploads it to Google Sheets with full error handling, logging, and retry logic.

## Features

- **Flexible Input**: Accept JSON from files or direct text input
- **Nested JSON Support**: Automatically flatten nested structures with configurable separators
- **Error Handling**: Comprehensive validation and error messages
- **Google Sheets Integration**: Direct upload using Google Sheets API with batch updates
- **Retry Logic**: Exponential backoff retry mechanism for API failures
- **Large File Support**: Tested with files up to 100MB (configurable)
- **Logging**: Detailed logging for debugging and monitoring
- **CLI Interface**: Full command-line interface with argparse
- **Type Hints**: Complete type annotations for better IDE support
- **Configuration**: Flexible configuration via environment variables or CLI arguments

## Project Structure

```
project/
├── main.py                 # CLI entry point
├── config.py              # Configuration management
├── json_to_csv.py         # JSON parsing and CSV conversion
├── sheets_uploader.py     # Google Sheets API integration
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Google Cloud Project with Sheets API enabled
- Service Account credentials (JSON file)

### Step 1: Clone/Download the Project

```bash
cd Project_A
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Set Up Google Sheets API

#### 3.1 Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the Google Sheets API:
   - Go to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"

#### 3.2 Create a Service Account

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "Service Account"
3. Fill in the service account name and click "Create"
4. Grant the "Editor" role (or customize permissions)
5. Click "Continue" and "Done"

#### 3.3 Create a Service Account Key

1. Click on the created service account
2. Go to "Keys" tab
3. Click "Add Key" > "Create new key"
4. Select JSON format
5. Save the JSON file as `credentials.json` in the project directory

#### 3.4 Share Spreadsheet with Service Account

1. Open `credentials.json` and copy the `client_email` value
2. Create a Google Sheet or use an existing one
3. Share it with the service account email (give Editor permissions)

### Step 4: Configuration (Optional)

Create a `.env` file in the project directory to set defaults:

```env
GOOGLE_CREDENTIALS_PATH=credentials.json
SPREADSHEET_NAME=My Data
SHEET_NAME=Sheet1
FLATTEN_NESTED=true
NESTED_SEPARATOR=.
LOG_LEVEL=INFO
MAX_FILE_SIZE_MB=100
RETRY_ATTEMPTS=3
RETRY_DELAY_SECONDS=1.0
```

All settings can also be overridden via command-line arguments.

## Usage

### Basic Usage

#### Upload local JSON file:

```bash
python main.py --input data.json --sheet "My Spreadsheet"
```

#### Convert raw JSON text:

```bash
python main.py --input '{"name": "John", "age": 30}' --sheet "Data"
```

#### Save CSV locally without uploading:

```bash
python main.py --input data.json --output converted.csv --no-upload
```

### Advanced Usage

#### Specify custom credentials and sheet:

```bash
python main.py \
  --input data.json \
  --sheet "Target Spreadsheet" \
  --sheet-name "CustomSheet" \
  --credentials /path/to/credentials.json
```

#### Clear existing sheet before uploading and disable flattening:

```bash
python main.py \
  --input data.json \
  --sheet "Data" \
  --clear \
  --no-flatten
```

#### Use custom separator for nested keys and enable debug logging:

```bash
python main.py \
  --input data.json \
  --sheet "Data" \
  --separator "__" \
  --log-level DEBUG
```

### CLI Reference

```bash
python main.py --help
```

#### Input Options:
- `--input` (required): JSON input (file path or raw JSON text)
- `--input-type`: Input type detection [auto|file|text] (default: auto)

#### Output Options:
- `--output`: Path to save CSV file locally (optional)
- `--no-upload`: Skip uploading to Google Sheets

#### Google Sheets Options:
- `--sheet`: Target spreadsheet name (overrides SPREADSHEET_NAME env)
- `--sheet-name`: Target worksheet name (default: Sheet1)
- `--credentials`: Path to credentials JSON (default: credentials.json)
- `--clear`: Clear existing sheet before uploading

#### Conversion Options:
- `--no-flatten`: Don't flatten nested JSON structures
- `--separator`: Separator for nested keys (default: .)

#### Logging Options:
- `--log-level`: [DEBUG|INFO|WARNING|ERROR] (default: INFO)

## Examples

### Example 1: Simple Flat JSON

Input file: `employees.json`
```json
[
  {"id": 1, "name": "Alice", "department": "Sales", "salary": 50000},
  {"id": 2, "name": "Bob", "department": "Engineering", "salary": 75000},
  {"id": 3, "name": "Charlie", "department": "Sales", "salary": 55000}
]
```

Command:
```bash
python main.py --input employees.json --sheet "Employees"
```

Output in Google Sheets:
```
id | name    | department    | salary
1  | Alice   | Sales         | 50000
2  | Bob     | Engineering   | 75000
3  | Charlie | Sales         | 55000
```

### Example 2: Nested JSON (Auto-Flattened)

Input file: `users.json`
```json
[
  {
    "id": 1,
    "name": "Alice",
    "address": {
      "street": "123 Main St",
      "city": "New York",
      "zip": "10001"
    }
  },
  {
    "id": 2,
    "name": "Bob",
    "address": {
      "street": "456 Oak Ave",
      "city": "Boston",
      "zip": "02101"
    }
  }
]
```

Command:
```bash
python main.py --input users.json --sheet "Users"
```

Output in Google Sheets (flattened with `.` separator):
```
id | name  | address.street  | address.city | address.zip
1  | Alice | 123 Main St     | New York     | 10001
2  | Bob   | 456 Oak Ave     | Boston       | 02101
```

### Example 3: Complex Nested Structures

Input with nested arrays:
```json
[
  {
    "id": 1,
    "name": "Project A",
    "tasks": [
      {"title": "Task 1", "completed": true},
      {"title": "Task 2", "completed": false}
    ]
  }
]
```

Command:
```bash
python main.py --input projects.json --sheet "Projects" --log-level DEBUG
```

The nested array is converted to JSON string to preserve structure:
```
id | name      | tasks
1  | Project A | [{"title": "Task 1", "completed": true}, {"title": "Task 2", "completed": false}]
```

## Error Handling

The application handles various error scenarios:

- **Invalid JSON**: Provides detailed error messages about JSON syntax errors
- **Missing Fields**: Automatically fills missing fields with empty strings
- **File Not Found**: Clear error message with file path
- **API Errors**: Automatic retry with exponential backoff
- **Large Files**: File size validation before processing
- **Authentication**: Detailed error messages for credential issues

## Logging

Logs include:
- JSON parsing and validation steps
- CSV conversion details (column count, row count)
- Google Sheets API operations
- Retry attempts and API failures
- File operations

Enable debug logging for troubleshooting:
```bash
python main.py --input data.json --sheet "Data" --log-level DEBUG
```

## API Integration Details

### Google Sheets API

- Uses Service Account authentication for server-to-server communication
- Implements batch updates for efficient data upload
- Automatically creates spreadsheets and worksheets if they don't exist
- Supports sharing control via service account credentials

### Retry Logic

- Implements exponential backoff with tenacity library
- Configurable retry attempts (default: 3)
- Configurable retry delay (default: 1.0s)
- Auto-retries on transient API failures

## Performance Considerations

### Large File Handling
- Tested up to 100MB JSON files
- Memory-efficient CSV generation
- Batch API updates for large datasets
- Configurable file size limits

### Optimization Tips
1. Use file input instead of text for large datasets
2. Enable sheet clearing to avoid duplicate data
3. Use custom separators for deeply nested structures
4. Increase log level to WARNING for production

## Troubleshooting

### Issue: "Credentials file not found"
- Ensure `credentials.json` is in the project directory
- Or specify the correct path: `--credentials /path/to/credentials.json`

### Issue: "Spreadsheet not found"
- Ensure the spreadsheet name is correct
- Verify the service account email has access to the spreadsheet
- Check that you've shared the sheet with the service account

### Issue: "Authentication failed"
- Verify credentials.json has not expired
- Check that Google Sheets API is enabled in your Cloud project
- Ensure service account has Editor role

### Issue: "Invalid JSON"
- Validate JSON format using online JSON validators
- Check for missing quotes or commas
- Ensure all nested structures are properly closed

## Development

### Running Tests

Create test files in the project directory and run:

```bash
python main.py --input test_data.json --sheet "Test" --log-level DEBUG
```

### Code Structure

- `JSONValidator`: Validates and parses JSON input
- `JSONFlattener`: Flattens nested JSON structures
- `CSVConverter`: Converts JSON to CSV format
- `SheetsAuthenticator`: Handles Google authentication
- `SheetsUploader`: Manages Google Sheets API operations
- `AppConfig`: Centralized configuration management

## Environment Variables

All configurable:\

```env
GOOGLE_CREDENTIALS_PATH      # Path to credentials JSON
SPREADSHEET_NAME            # Default spreadsheet name
SHEET_NAME                  # Default worksheet name
FLATTEN_NESTED              # true/false
NESTED_SEPARATOR            # Separator for nested keys
HANDLE_MISSING_FIELDS       # true/false
INCLUDE_HEADERS             # true/false
LOG_LEVEL                   # DEBUG/INFO/WARNING/ERROR
MAX_FILE_SIZE_MB            # Maximum file size in MB
RETRY_ATTEMPTS              # Number of retry attempts
RETRY_DELAY_SECONDS         # Initial retry delay
```

## Dependencies

- `google-auth-oauthlib`: Google authentication
- `google-auth-httplib2`: HTTP authentication
- `google-api-python-client`: Google Sheets API client
- `gspread`: Google Sheets Python library
- `pandas`: Data manipulation (optional, for advanced features)
- `python-dotenv`: Environment variable management
- `tenacity`: Retry logic with exponential backoff

## License

This project is provided as-is for educational and production use.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs with `--log-level DEBUG`
3. Verify Google API setup steps
4. Check that all dependencies are installed: `pip install -r requirements.txt`

## Best Practices

1. **Security**: Store credentials securely, never commit them to version control
2. **Logging**: Always review logs after first runs to ensure correct operation
3. **Testing**: Test with small datasets first before processing large files
4. **Backups**: Always keep backups of important data before bulk uploads
5. **Monitoring**: Use info/debug logging to monitor production operations
