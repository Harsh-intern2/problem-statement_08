# Utility functions for geospatial calculations and angle of arrival (AoA) handling
import numpy as np

def wrap_angle(angle_deg: float) -> float:
    """Wrap angle to [0, 360) degrees."""
    return angle_deg % 360

def angle_difference(angle1: float, angle2: float) -> float:
    """Compute smallest difference between two angles in degrees."""
    diff = (angle1 - angle2 + 180) % 360 - 180
    return diff

def bearing_to_xy(bearing_deg: float, distance_m: float) -> tuple:
    """Convert bearing and distance to x, y offset (meters)."""
    theta = np.radians(wrap_angle(bearing_deg))
    x = distance_m * np.sin(theta)
    y = distance_m * np.cos(theta)
    return x, y
