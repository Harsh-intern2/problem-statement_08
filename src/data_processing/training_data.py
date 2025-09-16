# Training data preparation for emitter location models
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from typing import Tuple

class TrainingDataPreparer:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.data = None

    def load_and_clean(self) -> pd.DataFrame:
        df = pd.read_csv(self.filepath)
        # Rename columns to match expected names
        col_map = {
            'Freq(MHZ)': 'frequency',
            'PRI(usec)': 'PRI',
            'PW(usec)': 'pulse_width',
            'Angle': 'aoa',
            'Time': 'timestamp',
            'DF_Q': 'df_quality'
        }
        for old, new in col_map.items():
            if old in df.columns:
                df = df.rename(columns={old: new})
        # Drop rows with missing or invalid values
        df = df.dropna()
        # Filter by DFQ (optional, e.g., keep only high-quality)
        df = df[df['df_quality'] >= 3]
        # Convert Lat/Lon to x/y (simple equirectangular projection, relative to first point)
        if 'Lat' in df.columns and 'Lon' in df.columns:
            lat0 = df['Lat'].iloc[0]
            lon0 = df['Lon'].iloc[0]
            R = 6371000  # Earth radius in meters
            df['x'] = (df['Lon'] - lon0) * np.cos(np.radians(lat0)) * (np.pi/180) * R
            df['y'] = (df['Lat'] - lat0) * (np.pi/180) * R
        self.data = df
        return df

    def feature_engineering(self) -> pd.DataFrame:
        df = self.data.copy()
        # Normalize features
        for col in ['frequency', 'PRI', 'pulse_width', 'aoa', 'df_quality']:
            min_val = df[col].min()
            max_val = df[col].max()
            df[col + '_norm'] = (df[col] - min_val) / (max_val - min_val + 1e-8)
        # Add time delta feature
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        df['time_delta'] = df['timestamp'].diff().dt.total_seconds().fillna(0)
        self.data = df
        return df

    def split_train_val(self, test_size: float = 0.2, random_state: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame]:
        df = self.data.copy()
        train_df, val_df = train_test_split(df, test_size=test_size, random_state=random_state)
        return train_df, val_df

    def prepare(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        self.load_and_clean()
        self.feature_engineering()
        return self.split_train_val()
