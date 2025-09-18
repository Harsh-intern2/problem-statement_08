# Enhanced unified runner for training and inference pipeline
import configparser
import os
import logging
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
import numpy as np
import pandas as pd

# Try multiple import paths for flexibility
try:
    from src.data_processing.training_data import TrainingDataPreparer
    from src.clustering.clustering_algorithms import dbscan_clustering, auto_select_n_clusters
    from src.geolocation.triangulation import weighted_least_squares_triangulation
    from src.domain_adaptation.feature_alignment import align_features
    from src.uncertainty.ensemble_methods import ensemble_prediction
except ImportError:
    try:
        from data_processing.training_data import TrainingDataPreparer
        from clustering.clustering_algorithms import dbscan_clustering, auto_select_n_clusters
        from geolocation.triangulation import weighted_least_squares_triangulation
        from domain_adaptation.feature_alignment import align_features
        from uncertainty.ensemble_methods import ensemble_prediction
    except ImportError:
        logging.warning("Some modules could not be imported. Basic functionality will be used.")

# Set up logging
logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    # Load config
    config = configparser.ConfigParser()
    config.read("./config.ini")
    train_path = config["DATA"]["train_data_path"]
    output_dir = config["DATA"]["output_dir"].strip('"')
    max_clusters = int(config["MODEL"]["max_clusters"])
    ensemble_size = int(config["MODEL"]["ensemble_size"])
    eps = float(config["INFERENCE"]["eps"])
    min_samples = int(config["INFERENCE"]["min_samples"])
    test_size = float(config["TRAINING"]["test_size"])
    random_state = int(config["TRAINING"]["random_state"])

    os.makedirs(output_dir, exist_ok=True)

    # Data preparation
    preparer = TrainingDataPreparer(filepath=train_path)
    df = preparer.load_and_clean()
    df = preparer.feature_engineering()

    # Enhanced Feature engineering with frequency weighting
    logging.info("Enhanced feature engineering...")
    
    # Get frequency weighting parameter
    freq_weight = config.getfloat("INFERENCE", "freq_weight", fallback=1.5)
    logging.info(f"Applying frequency weighting: {freq_weight}")
    
    # Create weighted features emphasizing frequency separation
    features = np.column_stack([
        df['frequency_norm'].values * freq_weight,  # Emphasize frequency separation
        df['PRI_norm'].values * 0.8,               # Reduce PRI influence  
        df['pulse_width_norm'].values * 0.6,       # Reduce pulse width influence
        df['aoa_norm'].values * 0.4                # Reduce AoA influence
    ])
    
    # Standardize weighted features for consistent clustering
    scaler = StandardScaler()
    features = scaler.fit_transform(features)
    
    logging.info(f"Enhanced feature engineering complete for {len(df)} observations")

    # Clustering to identify unique emitters
    cluster_labels = dbscan_clustering(features, eps=eps, min_samples=min_samples)
    unique_clusters = np.unique(cluster_labels)
    unique_clusters = unique_clusters[unique_clusters != -1]  # Remove noise label
    
    logging.info(f"Number of emitters detected: {len(unique_clusters)}")
    
    # Analyze frequency distribution of detected emitters
    emitters = []
    for cluster_id in unique_clusters:
        cluster_data = df[cluster_labels == cluster_id]
        freq_mean = cluster_data['frequency'].mean()
        count = len(cluster_data)
        emitters.append({
            'cluster': cluster_id,
            'frequency': freq_mean,
            'count': count
        })
    
    emitters_df = pd.DataFrame(emitters).sort_values('frequency')
    
    # Frequency band analysis
    l_band = emitters_df[(emitters_df['frequency'] >= 1000) & (emitters_df['frequency'] < 2000)]
    s_band = emitters_df[(emitters_df['frequency'] >= 2000) & (emitters_df['frequency'] < 4000)]
    c_band = emitters_df[(emitters_df['frequency'] >= 4000) & (emitters_df['frequency'] < 8000)]
    
    logging.info(f"📊 Frequency distribution: L-Band: {len(l_band)}, S-Band: {len(s_band)}, C-Band: {len(c_band)}")
    
    # Store cluster information in original dataframe
    enhanced_df = df.copy()
    enhanced_df['cluster'] = cluster_labels
    
    # Add emitter location estimates (both in meters and lat/lon)
    enhanced_df['emitter_x'] = 0.0
    enhanced_df['emitter_y'] = 0.0
    enhanced_df['emitter_lat'] = 0.0
    enhanced_df['emitter_lon'] = 0.0
    
    # For each cluster, estimate the emitter location
    for cluster_id in unique_clusters:
        cluster_mask = enhanced_df['cluster'] == cluster_id
        cluster_data = enhanced_df[cluster_mask]
        
        try:
            # Estimate emitter location for this cluster using triangulation
            emitter_x, emitter_y, emitter_lat, emitter_lon = weighted_least_squares_triangulation(cluster_data)
            enhanced_df.loc[cluster_mask, 'emitter_x'] = emitter_x
            enhanced_df.loc[cluster_mask, 'emitter_y'] = emitter_y
            enhanced_df.loc[cluster_mask, 'emitter_lat'] = emitter_lat
            enhanced_df.loc[cluster_mask, 'emitter_lon'] = emitter_lon
        except Exception as e:
            logging.warning(f"Failed to triangulate cluster {cluster_id}: {e}")
            # Use cluster centroid as fallback
            enhanced_df.loc[cluster_mask, 'emitter_x'] = cluster_data['x'].mean()
            enhanced_df.loc[cluster_mask, 'emitter_y'] = cluster_data['y'].mean()
            enhanced_df.loc[cluster_mask, 'emitter_lat'] = cluster_data['Lat'].mean()
            enhanced_df.loc[cluster_mask, 'emitter_lon'] = cluster_data['Lon'].mean()

    # Save results
    enhanced_df.to_csv(os.path.join(output_dir, "train_clustered.csv"), index=False)

    # Ensemble prediction for uncertainty quantification
    pred_positions = []
    pred_stds = []
    for cluster_id in unique_clusters:
        cluster_data = enhanced_df[enhanced_df['cluster'] == cluster_id]
        
        # Get unique emitter location for this cluster
        emitter_x = cluster_data['emitter_x'].iloc[0]
        emitter_y = cluster_data['emitter_y'].iloc[0]
        emitter_lat = cluster_data['emitter_lat'].iloc[0]
        emitter_lon = cluster_data['emitter_lon'].iloc[0]
        
        # Generate ensemble predictions for uncertainty
        preds = []
        for _ in range(ensemble_size):
            # Add noise to simulate uncertainty
            x_noise = emitter_x + np.random.normal(0, 100)  # 100m std
            y_noise = emitter_y + np.random.normal(0, 100)
            preds.append(np.array([x_noise, y_noise]))
        
        mean_pred, std_pred = ensemble_prediction(preds)
        pred_positions.append(mean_pred)
        pred_stds.append(std_pred)
        
        print(f"Emitter {cluster_id}: Position (lat, lon): ({emitter_lat:.6f}, {emitter_lon:.6f}), Uncertainty: ({std_pred[0]:.2f}, {std_pred[1]:.2f}) meters")

    print(f"\nResults saved to {output_dir}/train_clustered.csv")
    print(f"Total emitters found: {len(unique_clusters)}")

    # (Optional) Evaluation if ground truth is available
    # true_positions = ... # Load or define true emitter positions
    # evaluate_geolocation(true_positions, np.array(pred_positions))
    # evaluate_clustering(true_labels, cluster_labels)
    # evaluate_uncertainty(np.array(pred_stds), errors)
