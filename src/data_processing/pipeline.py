# Data Pipeline for Emitter Location Enhancement
# This module handles data ingestion, preprocessing, and feature engineering for radar observations.

import pandas as pd
import numpy as np
from typing import Tuple

# Constants for coordinate transformation (WGS84)
EARTH_RADIUS_KM = 6371.0

class DataPipeline:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.data = None

    def load_data(self) -> pd.DataFrame:
        """Load radar observation data from CSV."""
        self.data = pd.read_csv(self.filepath)
        return self.data

    def normalize_features(self) -> pd.DataFrame:
        """Normalize frequency, PRI, pulse width, AoA, and DFQ."""
        df = self.data.copy()
        for col in ['frequency', 'PRI', 'pulse_width', 'aoa', 'df_quality']:
            min_val = df[col].min()
            max_val = df[col].max()
            df[col + '_norm'] = (df[col] - min_val) / (max_val - min_val + 1e-8)
        self.data = df
        return df

    def transform_coordinates(self, ref_lat: float = None, ref_lon: float = None) -> pd.DataFrame:
        """Convert lat/lon to local tangent plane (meters)."""
        df = self.data.copy()
        if ref_lat is None:
            ref_lat = df['platform_lat'].mean()
        if ref_lon is None:
            ref_lon = df['platform_lon'].mean()
        lat_rad = np.radians(df['platform_lat'])
        lon_rad = np.radians(df['platform_lon'])
        ref_lat_rad = np.radians(ref_lat)
        ref_lon_rad = np.radians(ref_lon)
        dlat = lat_rad - ref_lat_rad
        dlon = lon_rad - ref_lon_rad
        x = EARTH_RADIUS_KM * dlon * np.cos(ref_lat_rad) * 1000
        y = EARTH_RADIUS_KM * dlat * 1000
        df['x'] = x
        df['y'] = y
        self.data = df
        return df

    def filter_by_dfq(self, min_quality: int = 3) -> pd.DataFrame:
        """Filter out observations with low DFQ (Direction Finding Quality)."""
        df = self.data.copy()
        df = df[df['df_quality'] >= min_quality]
        self.data = df
        return df

    def engineer_features(self) -> pd.DataFrame:
        """Add time deltas and burst features."""
        df = self.data.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        df['time_delta'] = df['timestamp'].diff().dt.total_seconds().fillna(0)
        # Optionally, add burst detection or windowing here
        self.data = df
        return df

    def run_pipeline(self) -> pd.DataFrame:
        self.load_data()
        self.normalize_features()
        self.transform_coordinates()
        self.filter_by_dfq()
        self.engineer_features()
        return self.data
