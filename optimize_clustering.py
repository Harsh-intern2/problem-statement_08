#!/usr/bin/env python3
"""
Optimize clustering parameters to get exactly 10 emitters with better frequency distribution
"""

import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
import configparser
import os
import sys

# Add src to path
sys.path.append('src')
try:
    from src.data_processing.training_data import TrainingDataPreparer
    from src.geolocation.triangulation import weighted_least_squares_triangulation
except ImportError:
    # Fallback for direct execution
    from data_processing.training_data import TrainingDataPreparer
    from geolocation.triangulation import weighted_least_squares_triangulation

def analyze_frequency_distribution(df, cluster_labels):
    """Analyze frequency distribution of clusters"""
    emitters = []
    unique_clusters = np.unique(cluster_labels)
    unique_clusters = unique_clusters[unique_clusters != -1]
    
    for cluster_id in unique_clusters:
        cluster_data = df[cluster_labels == cluster_id]
        freq_mean = cluster_data['frequency'].mean()
        count = len(cluster_data)
        emitters.append({
            'cluster': cluster_id,
            'frequency': freq_mean,
            'count': count
        })
    
    emitters_df = pd.DataFrame(emitters)
    
    # Frequency band analysis
    freq_bands = {
        'L-Band (1000-2000)': len(emitters_df[(emitters_df['frequency'] >= 1000) & (emitters_df['frequency'] < 2000)]),
        'S-Band (2000-4000)': len(emitters_df[(emitters_df['frequency'] >= 2000) & (emitters_df['frequency'] < 4000)]),
        'C-Band (4000-8000)': len(emitters_df[(emitters_df['frequency'] >= 4000) & (emitters_df['frequency'] < 8000)])
    }
    
    return emitters_df, freq_bands

def weighted_dbscan_clustering(df, eps=0.03, min_samples=15, freq_weight=2.0):
    """
    Enhanced DBSCAN clustering with frequency weighting to get better separation
    """
    # Create weighted features emphasizing frequency differences
    features = np.column_stack([
        df['frequency_norm'] * freq_weight,  # Emphasize frequency separation
        df['PRI_norm'] * 0.8,                # Reduce PRI influence  
        df['pulse_width_norm'] * 0.6,        # Reduce pulse width influence
        df['aoa_norm'] * 0.4                 # Reduce AoA influence
    ])
    
    # Standardize weighted features
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)
    
    # Apply DBSCAN
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    cluster_labels = dbscan.fit_predict(features_scaled)
    
    return cluster_labels

def optimize_for_10_emitters(df):
    """
    Find optimal parameters to get exactly 10 emitters with good frequency distribution
    """
    
    print("🎯 Optimizing clustering parameters for 10 emitters...")
    
    # Parameter ranges to test
    eps_values = [0.025, 0.03, 0.035, 0.04, 0.045]
    min_samples_values = [15, 18, 20, 25]
    freq_weights = [1.5, 2.0, 2.5]
    
    best_params = None
    best_score = float('inf')
    results = []
    
    for eps in eps_values:
        for min_samples in min_samples_values:
            for freq_weight in freq_weights:
                
                cluster_labels = weighted_dbscan_clustering(
                    df, eps=eps, min_samples=min_samples, freq_weight=freq_weight
                )
                
                unique_clusters = np.unique(cluster_labels)
                n_emitters = len(unique_clusters[unique_clusters != -1])
                
                if n_emitters == 0:
                    continue
                    
                emitters_df, freq_bands = analyze_frequency_distribution(df, cluster_labels)
                
                # Scoring function: prioritize 10 emitters + frequency diversity
                target_emitters = 10
                emitter_penalty = abs(n_emitters - target_emitters) * 100
                
                # Bonus for frequency diversity (prefer multiple bands)
                n_bands_with_emitters = sum(1 for count in freq_bands.values() if count > 0)
                diversity_bonus = n_bands_with_emitters * 10
                
                # Penalty for too many emitters in S-band (over-clustering)
                s_band_penalty = max(0, freq_bands['S-Band (2000-4000)'] - 7) * 20
                
                score = emitter_penalty + s_band_penalty - diversity_bonus
                
                results.append({
                    'eps': eps,
                    'min_samples': min_samples, 
                    'freq_weight': freq_weight,
                    'n_emitters': n_emitters,
                    'l_band': freq_bands['L-Band (1000-2000)'],
                    's_band': freq_bands['S-Band (2000-4000)'],
                    'c_band': freq_bands['C-Band (4000-8000)'],
                    'score': score
                })
                
                if n_emitters == target_emitters and score < best_score:
                    best_score = score
                    best_params = {
                        'eps': eps,
                        'min_samples': min_samples,
                        'freq_weight': freq_weight,
                        'cluster_labels': cluster_labels,
                        'emitters_df': emitters_df,
                        'freq_bands': freq_bands
                    }
                
                print(f"eps={eps}, min_samples={min_samples}, freq_weight={freq_weight} -> "
                      f"{n_emitters} emitters (L:{freq_bands['L-Band (1000-2000)']}, "
                      f"S:{freq_bands['S-Band (2000-4000)']}, C:{freq_bands['C-Band (4000-8000)']}) "
                      f"score={score:.1f}")
    
    # If no exact 10 emitters found, pick closest
    if best_params is None:
        results_df = pd.DataFrame(results)
        results_df = results_df[results_df['n_emitters'] > 0]
        
        if len(results_df) > 0:
            # Find closest to 10 emitters
            results_df['emitter_diff'] = abs(results_df['n_emitters'] - 10)
            best_idx = results_df['emitter_diff'].idxmin()
            best_result = results_df.loc[best_idx]
            
            print(f"\n⚠️ No exact 10 emitters found. Using closest: {best_result['n_emitters']} emitters")
            
            # Re-run with best parameters
            cluster_labels = weighted_dbscan_clustering(
                df, 
                eps=best_result['eps'],
                min_samples=best_result['min_samples'],
                freq_weight=best_result['freq_weight']
            )
            
            emitters_df, freq_bands = analyze_frequency_distribution(df, cluster_labels)
            
            best_params = {
                'eps': best_result['eps'],
                'min_samples': best_result['min_samples'],
                'freq_weight': best_result['freq_weight'],
                'cluster_labels': cluster_labels,
                'emitters_df': emitters_df,
                'freq_bands': freq_bands
            }
    
    return best_params

def update_config_and_rerun(best_params):
    """Update config.ini with optimized parameters"""
    
    config = configparser.ConfigParser()
    config.read('config.ini')
    
    # Update parameters
    config['INFERENCE']['eps'] = str(best_params['eps'])
    config['INFERENCE']['min_samples'] = str(best_params['min_samples'])
    
    # Save updated config
    with open('config.ini', 'w') as f:
        config.write(f)
    
    print(f"\n✅ Updated config.ini:")
    print(f"   eps = {best_params['eps']}")
    print(f"   min_samples = {best_params['min_samples']}")

def main():
    """Main optimization workflow"""
    
    print("🔍 Loading and analyzing current data...")
    
    # Load configuration
    config = configparser.ConfigParser()
    config.read('config.ini')
    train_path = config["DATA"]["train_data_path"]
    output_dir = config["DATA"]["output_dir"].strip('"')
    
    # Prepare data
    preparer = TrainingDataPreparer(filepath=train_path)
    df = preparer.load_and_clean()
    df = preparer.feature_engineering()
    
    print(f"📊 Loaded {len(df)} observations")
    
    # Current clustering analysis
    print("\n=== CURRENT CLUSTERING ANALYSIS ===")
    try:
        current_df = pd.read_csv('outputs/train_clustered.csv')
        current_labels = current_df['cluster'].values
        current_emitters, current_freq_bands = analyze_frequency_distribution(df, current_labels)
        
        print(f"Current emitters: {len(current_emitters)}")
        print("Current frequency distribution:")
        for band, count in current_freq_bands.items():
            print(f"  {band}: {count} emitters")
    except FileNotFoundError:
        print("No previous results found")
    
    # Optimize clustering
    print("\n=== OPTIMIZING CLUSTERING PARAMETERS ===")
    best_params = optimize_for_10_emitters(df)
    
    if best_params:
        print(f"\n🎯 OPTIMAL PARAMETERS FOUND:")
        print(f"   eps = {best_params['eps']}")
        print(f"   min_samples = {best_params['min_samples']}")
        print(f"   freq_weight = {best_params['freq_weight']}")
        print(f"\n📊 RESULTS:")
        print(f"   Total emitters: {len(best_params['emitters_df'])}")
        print(f"   Frequency distribution:")
        for band, count in best_params['freq_bands'].items():
            print(f"     {band}: {count} emitters")
        
        # Show emitter details
        print(f"\n📋 EMITTER BREAKDOWN:")
        emitters_sorted = best_params['emitters_df'].sort_values('frequency')
        for idx, row in emitters_sorted.iterrows():
            freq_band = "L-Band" if row['frequency'] < 2000 else "S-Band" if row['frequency'] < 4000 else "C-Band"
            print(f"   Emitter {row['cluster']}: {row['frequency']:.1f} MHz ({freq_band}) - {row['count']} observations")
        
        # Update configuration
        update_config_and_rerun(best_params)
        
        # Generate new results with optimized parameters
        print(f"\n🔄 Regenerating results with optimized parameters...")
        
        # Create enhanced dataframe with new clustering
        enhanced_df = df.copy()
        enhanced_df['cluster'] = best_params['cluster_labels']
        
        # Add emitter locations
        enhanced_df['emitter_x'] = 0.0
        enhanced_df['emitter_y'] = 0.0
        enhanced_df['emitter_lat'] = 0.0
        enhanced_df['emitter_lon'] = 0.0
        
        unique_clusters = np.unique(best_params['cluster_labels'])
        unique_clusters = unique_clusters[unique_clusters != -1]
        
        for cluster_id in unique_clusters:
            cluster_mask = enhanced_df['cluster'] == cluster_id
            cluster_data = enhanced_df[cluster_mask]
            
            try:
                emitter_x, emitter_y, emitter_lat, emitter_lon = weighted_least_squares_triangulation(cluster_data)
                enhanced_df.loc[cluster_mask, 'emitter_x'] = emitter_x
                enhanced_df.loc[cluster_mask, 'emitter_y'] = emitter_y
                enhanced_df.loc[cluster_mask, 'emitter_lat'] = emitter_lat
                enhanced_df.loc[cluster_mask, 'emitter_lon'] = emitter_lon
            except Exception as e:
                print(f"⚠️ Triangulation failed for cluster {cluster_id}: {e}")
                enhanced_df.loc[cluster_mask, 'emitter_x'] = cluster_data['x'].mean()
                enhanced_df.loc[cluster_mask, 'emitter_y'] = cluster_data['y'].mean()
                enhanced_df.loc[cluster_mask, 'emitter_lat'] = cluster_data['Lat'].mean()
                enhanced_df.loc[cluster_mask, 'emitter_lon'] = cluster_data['Lon'].mean()
        
        # Save optimized results
        os.makedirs(output_dir, exist_ok=True)
        enhanced_df.to_csv(os.path.join(output_dir, "train_clustered.csv"), index=False)
        
        print(f"✅ Optimized results saved to {output_dir}/train_clustered.csv")
        print(f"🎊 SUCCESS: Achieved {len(unique_clusters)} emitters with better frequency distribution!")
        
    else:
        print("❌ Could not find suitable parameters. Manual adjustment may be needed.")

if __name__ == "__main__":
    main()