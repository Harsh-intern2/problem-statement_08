import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.metrics import silhouette_score

def fine_tune_clustering_for_10_emitters():
    """
    Fine-tune clustering parameters to detect the expected 10 major emitters.
    """
    # Load and prepare data
    df = pd.read_csv('data/MockUp-Dist-2.csv')
    
    # Apply preprocessing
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
    
    # Normalize features
    for col in ['frequency', 'PRI', 'pulse_width', 'aoa', 'df_quality']:
        min_val = df[col].min()
        max_val = df[col].max()
        df[col + '_norm'] = (df[col] - min_val) / (max_val - min_val + 1e-8)
    
    features = df[["frequency_norm", "PRI_norm", "pulse_width_norm", "aoa_norm"]].values
    
    print("=== FINE-TUNING FOR 10 EMITTERS ===")
    print(f"Target: 10 major emitters (as identified in mock data analysis)")
    print()
    
    # Test smaller eps values to get more clusters
    eps_values = [0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05]
    min_samples_values = [10, 12, 15, 18, 20]
    
    results = []
    
    print("eps\tmin_samples\tn_clusters\tn_noise\tsilhouette\tcluster_sizes")
    print("-" * 80)
    
    for eps in eps_values:
        for min_samples in min_samples_values:
            dbscan = DBSCAN(eps=eps, min_samples=min_samples)
            cluster_labels = dbscan.fit_predict(features)
            
            n_clusters = len(set(cluster_labels)) - (1 if -1 in cluster_labels else 0)
            n_noise = list(cluster_labels).count(-1)
            
            silhouette = -1
            if n_clusters > 1:
                try:
                    silhouette = silhouette_score(features, cluster_labels)
                except:
                    silhouette = -1
            
            # Get cluster sizes
            unique_labels = np.unique(cluster_labels)
            cluster_sizes = []
            for label in unique_labels:
                if label != -1:
                    count = np.sum(cluster_labels == label)
                    cluster_sizes.append(count)
            
            cluster_sizes_str = str(sorted(cluster_sizes, reverse=True)[:5])  # Top 5 sizes
            
            results.append({
                'eps': eps,
                'min_samples': min_samples,
                'n_clusters': n_clusters,
                'n_noise': n_noise,
                'silhouette': silhouette,
                'cluster_labels': cluster_labels,
                'cluster_sizes': cluster_sizes
            })
            
            print(f"{eps:.3f}\t{min_samples}\t\t{n_clusters}\t\t{n_noise}\t\t{silhouette:.3f}\t\t{cluster_sizes_str}")
    
    print()
    
    # Find parameters that give us closer to 10 clusters
    target_results = [r for r in results if 8 <= r['n_clusters'] <= 15 and r['silhouette'] > 0.05]
    
    if target_results:
        # Sort by how close to 10 clusters, then by silhouette score
        target_results.sort(key=lambda x: (abs(x['n_clusters'] - 10), -x['silhouette']))
        
        print("=== BEST PARAMETERS FOR ~10 EMITTERS ===")
        print("eps\tmin_samples\tn_clusters\tn_noise\tsilhouette")
        print("-" * 55)
        
        for result in target_results[:5]:
            print(f"{result['eps']:.3f}\t{result['min_samples']}\t\t{result['n_clusters']}\t\t{result['n_noise']}\t\t{result['silhouette']:.3f}")
        
        best = target_results[0]
        print(f"\n=== RECOMMENDED PARAMETERS ===")
        print(f"eps = {best['eps']}")
        print(f"min_samples = {best['min_samples']}")
        print(f"Expected clusters: {best['n_clusters']}")
        print(f"Silhouette score: {best['silhouette']:.3f}")
        
        # Analyze the clusters with best parameters
        analyze_clusters_detailed(df, best['cluster_labels'], best['eps'], best['min_samples'])
        
        return best['eps'], best['min_samples']
    else:
        print("No suitable parameters found for 10 emitters. Try different ranges.")
        return None, None

def analyze_clusters_detailed(df, cluster_labels, eps, min_samples):
    """
    Detailed analysis of clusters with the optimal parameters.
    """
    print(f"\n=== DETAILED CLUSTER ANALYSIS (eps={eps}, min_samples={min_samples}) ===")
    
    unique_clusters = np.unique(cluster_labels)
    unique_clusters = unique_clusters[unique_clusters != -1]
    
    cluster_data = []
    
    for cluster_id in sorted(unique_clusters):
        cluster_obs = df[cluster_labels == cluster_id]
        
        # Get most common signature in this cluster
        signatures = cluster_obs.groupby(['frequency', 'PRI', 'pulse_width']).size()
        top_sig = signatures.idxmax()
        top_count = signatures.max()
        
        freq_stats = cluster_obs['frequency'].describe()
        pri_stats = cluster_obs['PRI'].describe()
        pw_stats = cluster_obs['pulse_width'].describe()
        
        cluster_info = {
            'id': cluster_id,
            'size': len(cluster_obs),
            'freq_mean': freq_stats['mean'],
            'freq_std': freq_stats['std'],
            'pri_mean': pri_stats['mean'],
            'pri_std': pri_stats['std'],
            'pw_mean': pw_stats['mean'],
            'pw_std': pw_stats['std'],
            'top_signature': top_sig,
            'top_count': top_count
        }
        
        cluster_data.append(cluster_info)
        
        print(f"\nCluster {cluster_id}: {len(cluster_obs)} observations")
        print(f"  Freq: {freq_stats['mean']:.1f} ± {freq_stats['std']:.1f} MHz")
        print(f"  PRI:  {pri_stats['mean']:.1f} ± {pri_stats['std']:.1f} μsec")
        print(f"  PW:   {pw_stats['mean']:.1f} ± {pw_stats['std']:.1f} μsec")
        print(f"  Dominant: F={top_sig[0]}MHz, PRI={top_sig[1]}μs, PW={top_sig[2]}μs ({top_count} obs)")
    
    # Compare with expected major signatures
    print(f"\n=== COMPARISON WITH EXPECTED SIGNATURES ===")
    raw_signatures = df.groupby(['frequency', 'PRI', 'pulse_width']).size().sort_values(ascending=False)
    major_expected = raw_signatures[raw_signatures >= 90]
    
    print("Expected major signatures (≥90 obs):")
    for i, ((freq, pri, pw), count) in enumerate(major_expected.items(), 1):
        print(f"  {i:2d}. F={freq}MHz, PRI={pri}μs, PW={pw}μs → {count} obs")
    
    print(f"\nDetected clusters: {len(unique_clusters)}")
    print(f"Expected signatures: {len(major_expected)}")
    
    return cluster_data

if __name__ == "__main__":
    eps, min_samples = fine_tune_clustering_for_10_emitters()