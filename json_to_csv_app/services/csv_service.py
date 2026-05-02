import os
import pandas as pd
import threading
import logging
from typing import Dict, Any, Tuple, List

logger = logging.getLogger(__name__)
file_lock = threading.Lock()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
CSV_FILE_PATH = os.path.join(OUTPUT_DIR, 'output.csv')

def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def append_to_csv(new_data: pd.DataFrame) -> Dict[str, Any]:
    """
    Appends the flattened DataFrame to the CSV file securely.
    Ensures stable column naming and absolutely no data shifting via pandas.reindex.
    """
    if new_data is None or new_data.empty:
        return {"added": 0, "message": "No valid data to append."}

    ensure_output_dir()
    
    with file_lock:
        if os.path.exists(CSV_FILE_PATH) and os.path.getsize(CSV_FILE_PATH) > 0:
            # 1. Load existing CSV
            existing_df = pd.read_csv(CSV_FILE_PATH, dtype=str)
            
            # 2. Maintain a global set of all columns ever seen
            # existing columns take precedence for ordering
            global_columns = list(existing_df.columns)
            for col in new_data.columns:
                if col not in global_columns:
                    global_columns.append(col)
            
            # 3. Align all columns using reindex()
            # This ensures both dataframes perfectly match the global schema before merging, preventing shifting
            existing_df = existing_df.reindex(columns=global_columns)
            new_data_aligned = new_data.reindex(columns=global_columns)
            
            # 4. Merge with new flattened data
            combined_df = pd.concat([existing_df, new_data_aligned], ignore_index=True)
            
            # 5. Fill missing fields with empty string ("")
            combined_df = combined_df.fillna("")
            
            # Optional: Deduplicate rows to prevent appending the exact same file twice
            initial_count = len(combined_df)
            combined_df = combined_df.drop_duplicates()
            duplicates = initial_count - len(combined_df)
            added = len(combined_df) - len(existing_df)
            
            # Append safely (rewrite the file with aligned columns)
            combined_df.to_csv(CSV_FILE_PATH, index=False, encoding='utf-8')
            
        else:
            # If CSV does not exist: Create it with full headers
            combined_df = new_data.fillna("")
            combined_df = combined_df.drop_duplicates()
            combined_df.to_csv(CSV_FILE_PATH, index=False, encoding='utf-8')
            added = len(combined_df)
            duplicates = len(new_data) - added
            
        return {"added": added, "duplicates": duplicates, "message": "Successfully appended data."}

def get_csv_stats() -> Tuple[int, int]:
    if not os.path.exists(CSV_FILE_PATH):
        return 0, 0
    with file_lock:
        try:
            with open(CSV_FILE_PATH, 'r', encoding='utf-8') as f:
                header = f.readline()
                if not header: return 0, 0
                cols = len(header.split(','))
                rows = sum(1 for _ in f)
            return rows, cols
        except Exception:
            return 0, 0

def get_csv_preview(page: int = 1, per_page: int = 50) -> Tuple[List[str], List[Dict[str, Any]]]:
    if not os.path.exists(CSV_FILE_PATH) or os.path.getsize(CSV_FILE_PATH) == 0:
        return [], []
    with file_lock:
        try:
            skip = range(1, (page - 1) * per_page + 1) if page > 1 else None
            df = pd.read_csv(CSV_FILE_PATH, skiprows=skip, nrows=per_page, dtype=str)
            df = df.fillna("")
            
            headers = list(df.columns)
            rows = []
            start_idx = (page - 1) * per_page
            for idx, row in df.iterrows():
                rows.append({
                    "index": start_idx + int(idx),
                    "data": row.tolist()
                })
            return headers, rows
        except Exception:
            return [], []

def delete_row(row_index: int) -> bool:
    if not os.path.exists(CSV_FILE_PATH) or os.path.getsize(CSV_FILE_PATH) == 0:
        return False
    with file_lock:
        try:
            df = pd.read_csv(CSV_FILE_PATH, dtype=str)
            if row_index < 0 or row_index >= len(df):
                return False
                
            # Drop by positional index
            df = df.drop(df.index[row_index])
            df.to_csv(CSV_FILE_PATH, index=False, encoding='utf-8')
            return True
        except Exception as e:
            logger.error(f"Error deleting row {row_index}: {e}")
            return False

def reset_csv():
    with file_lock:
        if os.path.exists(CSV_FILE_PATH):
            os.remove(CSV_FILE_PATH)
