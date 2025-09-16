# Evaluation and validation routines for emitter location models
import pandas as pd
import numpy as np
from src.geolocation.error_metrics import circular_error_probable, error_ellipse, dilution_of_precision


def evaluate_geolocation(true_positions: np.ndarray, pred_positions: np.ndarray):
    errors = pred_positions - true_positions
    cep = circular_error_probable(errors)
    ellipse = error_ellipse(errors)
    print(f"CEP: {cep:.2f} m, Error Ellipse (major, minor, angle): {ellipse}")
    return cep, ellipse

def evaluate_bearing(true_bearing: np.ndarray, pred_bearing: np.ndarray):
    """Evaluate bearing estimation error."""
    bearing_error = np.abs((pred_bearing - true_bearing + 180) % 360 - 180)
    mean_error = np.mean(bearing_error)
    print(f"Mean bearing error: {mean_error:.2f} degrees")
    return mean_error

def evaluate_clustering(true_labels: np.ndarray, pred_labels: np.ndarray):
    from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
    ari = adjusted_rand_score(true_labels, pred_labels)
    nmi = normalized_mutual_info_score(true_labels, pred_labels)
    print(f"Clustering ARI: {ari:.3f}, NMI: {nmi:.3f}")
    return ari, nmi

def evaluate_uncertainty(pred_stds: np.ndarray, errors: np.ndarray):
    # Simple calibration: compare predicted std to actual error
    actual_error = np.linalg.norm(errors, axis=1)
    mean_pred_std = np.mean(pred_stds)
    mean_actual_error = np.mean(actual_error)
    print(f"Mean predicted std: {mean_pred_std:.2f}, Mean actual error: {mean_actual_error:.2f}")
    return mean_pred_std, mean_actual_error
