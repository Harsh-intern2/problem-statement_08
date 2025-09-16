# Clustering algorithms for unsupervised emitter discovery
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score

from .dtw import dtw_distance
from typing import Tuple, List


def dbscan_clustering(features: np.ndarray, eps: float = 0.3, min_samples: int = 5, use_dtw: bool = False, sequences: List[List[float]] = None) -> np.ndarray:
    """Cluster features using DBSCAN, optionally with DTW distance for sequences (e.g., PRI)."""
    if use_dtw and sequences is not None:
        # Compute pairwise DTW distance matrix
        n = len(sequences)
        D = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
                d = dtw_distance(sequences[i], sequences[j])
                D[i, j] = D[j, i] = d
        model = DBSCAN(eps=eps, min_samples=min_samples, metric='precomputed')
        labels = model.fit_predict(D)
        return labels
    else:
        model = DBSCAN(eps=eps, min_samples=min_samples)
        labels = model.fit_predict(features)
        return labels

def gmm_clustering(features: np.ndarray, n_components: int) -> np.ndarray:
    """Cluster features using Gaussian Mixture Model."""
    model = GaussianMixture(n_components=n_components, covariance_type='full')
    labels = model.fit_predict(features)
    return labels

def auto_select_n_clusters(features: np.ndarray, max_clusters: int = 10) -> int:
    """Automatically select the number of clusters using silhouette score."""
    best_score = -1
    best_n = 2
    for n in range(2, max_clusters + 1):
        gmm = GaussianMixture(n_components=n)
        labels = gmm.fit_predict(features)
        score = silhouette_score(features, labels)
        if score > best_score:
            best_score = score
            best_n = n
    return best_n
