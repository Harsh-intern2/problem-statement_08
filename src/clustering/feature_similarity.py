# Feature similarity metrics for clustering
import numpy as np
from scipy.spatial.distance import mahalanobis
from typing import Optional

def mahalanobis_distance_matrix(X: np.ndarray, VI: Optional[np.ndarray] = None) -> np.ndarray:
    """Compute Mahalanobis distance matrix for feature array X."""
    n = X.shape[0]
    if VI is None:
        VI = np.linalg.inv(np.cov(X, rowvar=False))
    D = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            D[i, j] = mahalanobis(X[i], X[j], VI)
    return D
