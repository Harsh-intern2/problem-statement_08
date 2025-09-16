import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt

def find_optimal_clustering_parameters():
    """
    Find optimal DBSCAN parameters to detect the correct number of emitters.
    """
    # Load data manually to avoid import issues
    df = pd.read_csv('data/MockUp-Dist-2.csv')
    
    # Apply same preprocessing as TrainingDataPreparer
    # Rename columns to match expected names
    col_map = {
        'Freq(MHZ)': 'frequency',
        'PRI(usec)': 'PRI',
        'PW(usec)': 'pulse_width',
        'Angle': 'aoa',
        'Time': 'timestamp',
        'DF_Q': 'df_quality'
    }
    for old, new in col_map.items():
        if old in df.columns:
            df = df.rename(columns={old: new})
    
    # Drop rows with missing or invalid values
    df = df.dropna()
    # Filter by DFQ (keep only high-quality)
    df = df[df['df_quality'] >= 3]
    
    # Normalize features
    for col in ['frequency', 'PRI', 'pulse_width', 'aoa', 'df_quality']:
        min_val = df[col].min()
        max_val = df[col].max()
        df[col + '_norm'] = (df[col] - min_val) / (max_val - min_val + 1e-8)
    
    # Use the same features as the pipeline
    features = df[["frequency_norm", "PRI_norm", "pulse_width_norm", "aoa_norm"]].values
    
    print("=== CLUSTERING PARAMETER OPTIMIZATION ===")
    print(f"Feature shape: {features.shape}")
    print(f"Feature ranges after normalization:")
    for i, col in enumerate(["frequency_norm", "PRI_norm", "pulse_width_norm", "aoa_norm"]):
        print(f"  {col}: {features[:, i].min():.4f} to {features[:, i].max():.4f}")
    print()
    
    # Test different eps values
    eps_values = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1, 0.15, 0.2]
    min_samples_values = [3, 5, 10, 15, 20]
    
    results = []
    
    print("Testing different DBSCAN parameters...")
    print("eps\tmin_samples\tn_clusters\tn_noise\tsilhouette")
    print("-" * 55)
    
    for eps in eps_values:
        for min_samples in min_samples_values:
            # Apply DBSCAN
            dbscan = DBSCAN(eps=eps, min_samples=min_samples)
            cluster_labels = dbscan.fit_predict(features)
            
            # Count clusters and noise
            n_clusters = len(set(cluster_labels)) - (1 if -1 in cluster_labels else 0)
            n_noise = list(cluster_labels).count(-1)
            
            # Calculate silhouette score if we have clusters
            silhouette = -1
            if n_clusters > 1:
                try:
                    silhouette = silhouette_score(features, cluster_labels)
                except:
                    silhouette = -1
            
            results.append({
                'eps': eps,
                'min_samples': min_samples,
                'n_clusters': n_clusters,
                'n_noise': n_noise,
                'silhouette': silhouette,
                'cluster_labels': cluster_labels
            })
            
            print(f"{eps:.2f}\t{min_samples}\t\t{n_clusters}\t\t{n_noise}\t\t{silhouette:.3f}")
    
    print()
    
    # Find best parameters (targeting 5-10 clusters with good silhouette score)
    good_results = [r for r in results if 5 <= r['n_clusters'] <= 15 and r['silhouette'] > 0.1]
    
    if good_results:
        # Sort by silhouette score
        good_results.sort(key=lambda x: x['silhouette'], reverse=True)
        
        print("=== BEST PARAMETER COMBINATIONS ===")
        print("Targeting 5-15 clusters with good separation:")
        print("eps\tmin_samples\tn_clusters\tn_noise\tsilhouette")
        print("-" * 55)
        
        for result in good_results[:10]:
            print(f"{result['eps']:.2f}\t{result['min_samples']}\t\t{result['n_clusters']}\t\t{result['n_noise']}\t\t{result['silhouette']:.3f}")
        
        # Recommend best parameters
        best = good_results[0]
        print(f"\n=== RECOMMENDED PARAMETERS ===")
        print(f"eps = {best['eps']}")
        print(f"min_samples = {best['min_samples']}")
        print(f"Expected clusters: {best['n_clusters']}")
        print(f"Silhouette score: {best['silhouette']:.3f}")
        
        return best['eps'], best['min_samples'], best['cluster_labels']
    else:
        print("No good parameter combinations found. Consider adjusting the search range.")
        return None, None, None

def analyze_cluster_characteristics(df, cluster_labels, eps, min_samples):
    """
    Analyze the characteristics of clusters found with optimal parameters.
    """
    if cluster_labels is None:
        return
        
    print(f"\n=== CLUSTER ANALYSIS (eps={eps}, min_samples={min_samples}) ===")
    
    unique_clusters = np.unique(cluster_labels)
    unique_clusters = unique_clusters[unique_clusters != -1]  # Remove noise
    
    for cluster_id in unique_clusters:
        cluster_data = df[cluster_labels == cluster_id]
        
        print(f"\nCluster {cluster_id}: {len(cluster_data)} observations")
        
        # Analyze signal characteristics
        freq_stats = cluster_data['frequency'].describe()
        pri_stats = cluster_data['PRI'].describe()
        pw_stats = cluster_data['pulse_width'].describe()
        
        print(f"  Frequency: {freq_stats['mean']:.1f} ± {freq_stats['std']:.1f} MHz")
        print(f"  PRI: {pri_stats['mean']:.1f} ± {pri_stats['std']:.1f} μsec")  
        print(f"  Pulse Width: {pw_stats['mean']:.1f} ± {pw_stats['std']:.1f} μsec")
        
        # Show most common signature in this cluster
        signatures = cluster_data.groupby(['frequency', 'PRI', 'pulse_width']).size()
        top_sig = signatures.idxmax()
        top_count = signatures.max()
        
        print(f"  Dominant signature: F={top_sig[0]}MHz, PRI={top_sig[1]}μs, PW={top_sig[2]}μs ({top_count} obs)")

if __name__ == "__main__":
    eps, min_samples, cluster_labels = find_optimal_clustering_parameters()
    
    if eps is not None:
        # Load data again for analysis - use same preprocessing
        df = pd.read_csv('data/MockUp-Dist-2.csv')
        
        # Apply same preprocessing
        col_map = {
            'Freq(MHZ)': 'frequency',
            'PRI(usec)': 'PRI', 
            'PW(usec)': 'pulse_width',
            'Angle': 'aoa',
            'Time': 'timestamp',
            'DF_Q': 'df_quality'
        }
        for old, new in col_map.items():
            if old in df.columns:
                df = df.rename(columns={old: new})
        
        df = df.dropna()
        df = df[df['df_quality'] >= 3]
        
        analyze_cluster_characteristics(df, cluster_labels, eps, min_samples)