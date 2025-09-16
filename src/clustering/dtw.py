# Dynamic Time Warping (DTW) for sequence similarity in PRI and pulse width
import numpy as np
from typing import List

def dtw_distance(seq1: List[float], seq2: List[float]) -> float:
    """Compute DTW distance between two sequences."""
    n, m = len(seq1), len(seq2)
    dtw = np.full((n+1, m+1), np.inf)
    dtw[0, 0] = 0
    for i in range(1, n+1):
        for j in range(1, m+1):
            cost = abs(seq1[i-1] - seq2[j-1])
            dtw[i, j] = cost + min(dtw[i-1, j],    # insertion
                                   dtw[i, j-1],    # deletion
                                   dtw[i-1, j-1])  # match
    return dtw[n, m]
