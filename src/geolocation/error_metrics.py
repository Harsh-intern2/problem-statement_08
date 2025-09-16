# Error metrics for geolocation accuracy
import numpy as np
from typing import Tuple


def circular_error_probable(errors: np.ndarray) -> float:
    """Compute Circular Error Probable (CEP) for 2D position errors."""
    dists = np.linalg.norm(errors, axis=1)
    return np.percentile(dists, 50)

def error_ellipse(errors: np.ndarray, confidence: float = 0.5) -> tuple:
    """Compute error ellipse (major, minor axes, angle) for 2D errors."""
    cov = np.cov(errors, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)
    order = eigvals.argsort()[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    chi2_val = {0.5: 1.386, 0.9: 4.605, 0.95: 5.991, 0.99: 9.210}[confidence]
    major = np.sqrt(eigvals[0] * chi2_val)
    minor = np.sqrt(eigvals[1] * chi2_val)
    angle = np.degrees(np.arctan2(eigvecs[1, 0], eigvecs[0, 0]))
    return major, minor, angle


def dilution_of_precision(geometry: np.ndarray) -> float:
    """Compute Dilution of Precision (DOP) for receiver geometry.
    geometry: Nx2 array of (x, y) positions
    """
    if geometry.shape[0] < 2:
        return float('inf')
    cov = np.cov(geometry, rowvar=False)
    eigvals = np.linalg.eigvalsh(cov)
    if np.any(eigvals <= 0):
        return float('inf')
    return np.sqrt(eigvals.max() / (eigvals.min() + 1e-8))
