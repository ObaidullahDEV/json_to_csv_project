# Quick Start Guide

Get up and running with JSON to Google Sheets in 5 minutes.

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Test Without Google Sheets (Optional)

Test the core JSON→CSV functionality:

```bash
python test_conversion.py
```

This will:
- Parse and validate JSON
- Convert to CSV with various options
- Save example outputs
- Verify no Google API setup needed for conversion

## 3. Set Up Google Sheets API

### Quick Setup (3 steps):

1. **Get credentials:**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create project → Enable Sheets API → Create Service Account → Download JSON key
   - Save as `credentials.json` in project folder

2. **Share your spreadsheet:**
   - Copy `client_email` from `credentials.json`
   - Share your Google Sheet with that email address

3. **Test the integration:**
   ```bash
   python main.py --input example_employees.json --sheet "Test Sheet"
   ```

## 4. Common Commands

```bash
# Simple usage
python main.py --input data.json --sheet "My Sheet"

# Save CSV locally
python main.py --input data.json --output data.csv --no-upload

# Flatten nested JSON with custom separator
python main.py --input data.json --sheet "Data" --separator "__"

# Clear existing data before upload
python main.py --input data.json --sheet "Data" --clear

# Debug mode
python main.py --input data.json --sheet "Data" --log-level DEBUG
```

## 5. Input Format

Supports any JSON format:

**Flat JSON:**
```json
[
  {"id": 1, "name": "Alice"},
  {"id": 2, "name": "Bob"}
]
```

**Or nested (auto-flattened):**
```json
[
  {
    "id": 1,
    "contact": {
      "email": "alice@example.com",
      "phone": "555-1234"
    }
  }
]
```

**Converts to CSV:**
```
id | contact.email        | contact.phone
1  | alice@example.com    | 555-1234
```

## 6. Troubleshooting

| Issue | Solution |
|-------|----------|
| "Credentials file not found" | Download from Google Cloud, save as `credentials.json` |
| "Spreadsheet not found" | Create the sheet or share it with service account email |
| "Import error" | Run: `pip install -r requirements.txt` |
| Invalid JSON | Validate at [jsonlint.com](https://www.jsonlint.com/) |

## 7. Next Steps

- Read full documentation: `README.md`
- Explore CLI options: `python main.py --help`
- Check logs: Add `--log-level DEBUG`
- Process large files: `--max-file-size-mb 500`

---

**Need help?** Check README.md for detailed documentation and examples.
