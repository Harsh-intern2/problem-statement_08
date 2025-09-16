# Triangulation and geolocation estimation for emitter location
import numpy as np
import pandas as pd
from typing import Tuple

def weighted_least_squares_triangulation(df: pd.DataFrame) -> Tuple[float, float, float, float]:
    """Estimate emitter location using AoA and platform positions with DFQ weighting.
    Handles degenerate/collinear cases and stabilizes solution.
    df: DataFrame with columns ['x', 'y', 'aoa', 'df_quality', 'Lat', 'Lon']
    Returns: (x_est, y_est, lat_est, lon_est) - both in meters and lat/lon coordinates
    """
    if len(df) < 2:
        raise ValueError("At least two observations required for triangulation.")
    
    # Get platform positions
    x_platform = df['x'].values
    y_platform = df['y'].values
    lat_platform = df['Lat'].values
    lon_platform = df['Lon'].values
    
    # Convert bearing angles to radians
    bearing_rad = np.radians(df['aoa'].values)
    
    # Quality weights
    w = df['df_quality'].values.astype(float)
    
    # Simple triangulation using bearing intersection
    # Each bearing line: x_emitter = x_platform + r*cos(bearing), y_emitter = y_platform + r*sin(bearing)
    # We'll find the point that minimizes weighted distance to all bearing lines
    
    # Use least squares to find intersection point
    # For each bearing line: (x-x_platform)*sin(bearing) - (y-y_platform)*cos(bearing) = 0
    A = []
    b = []
    weights = []
    
    for i in range(len(df)):
        sin_bearing = np.sin(bearing_rad[i])
        cos_bearing = np.cos(bearing_rad[i])
        A.append([sin_bearing, -cos_bearing])
        b.append(x_platform[i] * sin_bearing - y_platform[i] * cos_bearing)
        weights.append(w[i])
    
    A = np.array(A)
    b = np.array(b)
    W = np.diag(weights)
    
    try:
        # Weighted least squares solution
        AtW = A.T @ W
        sol = np.linalg.pinv(AtW @ A) @ (AtW @ b)
        x_est = sol[0]
        y_est = sol[1]
    except Exception:
        # Fallback: use centroid of platform positions
        x_est = np.mean(x_platform)
        y_est = np.mean(y_platform)
    
    # Convert back to lat/lon
    # Use the first observation as reference
    lat0 = lat_platform[0]
    lon0 = lon_platform[0]
    R = 6371000  # Earth radius in meters
    
    lat_est = lat0 + (y_est / R) * (180/np.pi)
    lon_est = lon0 + (x_est / (R * np.cos(np.radians(lat0)))) * (180/np.pi)
    
    return x_est, y_est, lat_est, lon_est
