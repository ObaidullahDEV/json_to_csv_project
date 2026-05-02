import pandas as pd
from typing import List, Dict, Any, Union

def flatten_json(data: Union[Dict[str, Any], List[Dict[str, Any]]]) -> pd.DataFrame:
    """
    Flattens a deeply nested JSON object or list of objects into a pandas DataFrame.
    Uses pandas.json_normalize with sep='_' to ensure output schema reads as section_fieldname.
    """
    if isinstance(data, dict):
        data = [data]
    
    # pandas.json_normalize flattens nested dicts. 
    # sep='_' formats keys perfectly: 'identification_brand'
    df = pd.json_normalize(data, sep='_')
    
    # Fill any missing values with empty string as strictly requested
    df = df.fillna("")
    return df

def process_json(data: Any) -> pd.DataFrame:
    """Entry point for routing module."""
    return flatten_json(data)
