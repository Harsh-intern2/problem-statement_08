# Model training script for emitter clustering and geolocation
import pandas as pd
import numpy as np
from src.data_processing.training_data import TrainingDataPreparer
from src.clustering.clustering_algorithms import dbscan_clustering, auto_select_n_clusters
from src.geolocation.triangulation import weighted_least_squares_triangulation
from src.domain_adaptation.feature_alignment import align_features
from src.uncertainty.ensemble_methods import ensemble_prediction

if __name__ == "__main__":
    # 1. Prepare training and validation data
    preparer = TrainingDataPreparer(filepath="../mock_data/obs1.csv")
    train_df, val_df = preparer.prepare()

    # 2. Feature selection
    train_features = train_df[["frequency_norm", "PRI_norm", "pulse_width_norm", "aoa_norm"]].values
    val_features = val_df[["frequency_norm", "PRI_norm", "pulse_width_norm", "aoa_norm"]].values

    # 3. Domain adaptation (align train and val features)
    train_aligned, val_aligned = align_features(train_features, val_features)

    # 4. Clustering (unsupervised emitter discovery)
    n_emitters = auto_select_n_clusters(train_aligned, max_clusters=6)
    print(f"[TRAIN] Estimated number of emitters: {n_emitters}")
    train_labels = dbscan_clustering(train_aligned, eps=0.2, min_samples=5)
    train_df["emitter_label"] = train_labels

    # 5. Geolocation estimation for each emitter (ensemble for uncertainty)
    for emitter in np.unique(train_labels):
        if emitter == -1:
            continue
        group = train_df[train_df["emitter_label"] == emitter]
        preds = []
        for _ in range(5):
            x_est, y_est = weighted_least_squares_triangulation(group)
            preds.append(np.array([x_est, y_est]) + np.random.normal(0, 5, 2))
        mean_pred, std_pred = ensemble_prediction(preds)
        print(f"[TRAIN] Emitter {emitter}: Position (x, y): ({mean_pred[0]:.2f}, {mean_pred[1]:.2f}), Uncertainty: ({std_pred[0]:.2f}, {std_pred[1]:.2f})")

    # 6. (Optional) Save model artifacts, cluster assignments, etc.
    train_df.to_csv("train_clustered.csv", index=False)
    val_df.to_csv("val_data.csv", index=False)
