# Data I/O utilities for reading/writing radar observation data
import pandas as pd
import json
from typing import Any

def read_csv(filepath: str) -> pd.DataFrame:
    return pd.read_csv(filepath)

def write_csv(df: pd.DataFrame, filepath: str):
    df.to_csv(filepath, index=False)

def read_json(filepath: str) -> Any:
    with open(filepath, 'r') as f:
        return json.load(f)

def write_json(data: Any, filepath: str):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
