# Main entry point for running the emitter location pipeline

from src.data_processing.pipeline import DataPipeline
from src.clustering.clustering_algorithms import dbscan_clustering, auto_select_n_clusters
from src.clustering.feature_similarity import mahalanobis_distance_matrix
from src.geolocation.triangulation import weighted_least_squares_triangulation
from src.domain_adaptation.feature_alignment import align_features
from src.uncertainty.ensemble_methods import ensemble_prediction
import numpy as np


# Example usage: process a radar observation CSV file
if __name__ == "__main__":
    # 1. Data pipeline
    pipeline = DataPipeline(filepath="../mock_data/obs1.csv")
    df = pipeline.run_pipeline()

    # 2. Feature selection for clustering
    features = df[["frequency_norm", "PRI_norm", "pulse_width_norm", "aoa_norm"]].values

    # --- Domain Adaptation: Feature Alignment (simulate with source=features, target=features) ---
    # In real use, align with source (train) and target (mock) features
    features_aligned, _ = align_features(features, features)

    # 3. Auto-select number of clusters (emitters)
    n_emitters = auto_select_n_clusters(features_aligned, max_clusters=6)
    print(f"Estimated number of emitters: {n_emitters}")

    # 4. Cluster pulses into emitter groups
    labels = dbscan_clustering(features_aligned, eps=0.2, min_samples=5)
    df["emitter_label"] = labels

    # 5. For each emitter group, estimate geolocation with uncertainty (ensemble)
    for emitter in np.unique(labels):
        if emitter == -1:
            continue  # Skip noise
        group = df[df["emitter_label"] == emitter]
        # Simulate ensemble predictions (e.g., from multiple models)
        preds = []
        for _ in range(5):
            x_est, y_est = weighted_least_squares_triangulation(group)
            # Add small noise to simulate model variance
            preds.append(np.array([x_est, y_est]) + np.random.normal(0, 5, 2))
        mean_pred, std_pred = ensemble_prediction(preds)
        print(f"Emitter {emitter}: Estimated position (x, y): ({mean_pred[0]:.2f}, {mean_pred[1]:.2f}) meters, Uncertainty (std): ({std_pred[0]:.2f}, {std_pred[1]:.2f})")
