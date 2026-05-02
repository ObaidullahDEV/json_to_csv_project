# JSON to CSV Appender

A production-ready local web application that allows users to repeatedly upload JSON files, where ALL uploaded data is continuously appended into ONE master CSV file.

## Key Features

- **Append-only behavior**: Data is appended without overwriting existing data.
- **Dynamic Schema Evolution**: Automatically detects new keys in JSON uploads and expands the CSV with new columns smoothly.
- **Duplicate Handling**: Uses generating hashing on rows to prevent appending exact duplicate rows across uploads.
- **Support Nested JSON**: Deeply nested JSON structures are automatically flattened.

## Project Structure

- `app.py`: Flask application initialization.
- `routes/main_routes.py`: Flask request handlers.
- `services/json_processor.py`: JSON flattening and hashing logic.
- `services/csv_service.py`: Safely manages locking, appending, and updating CSV files.
- `output/output.csv`: The persistent data store.

## How to Run Locally

### Prerequisites
- Python 3.8+
- Virtual environment (recommended)

### Setup
1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
2. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python app.py
   ```
5. Open your browser and navigate to: `http://127.0.0.1:5000`

## Usage
- **Upload File**: Drag and drop a JSON file, or click 'Browse Files'.
- **Paste JSON**: Paste raw JSON data in the provided text area.
- Click **Upload & Append**. Data is safely merged and added to `output/output.csv`.
- Preview and total row/column counts will automatically refresh.
- Use **Download CSV** to grab your compiled dataset at any time!
