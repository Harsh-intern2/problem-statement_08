# Script to print number of detected emitters and their estimated locations
import pandas as pd
import numpy as np

def print_emitter_locations():
    """
    Print information about detected emitters and their triangulated locations.
    """
    try:
        # Read the clustered results
        df = pd.read_csv('outputs/train_clustered.csv')
        
        print(f"Total observations: {len(df)}")
        
        # Check for cluster column
        cluster_col = None
        for col in df.columns:
            if col.lower() in ['cluster', 'emitter_label', 'label']:
                cluster_col = col
                break
        
        if cluster_col is None:
            print("Error: No cluster/emitter column found")
            print(f"Available columns: {list(df.columns)}")
            return
        
        # Get unique emitters (excluding noise points labeled as -1)
        unique_emitters = df[cluster_col].unique()
        unique_emitters = unique_emitters[unique_emitters != -1]
        
        print(f"Number of unique emitters detected: {len(unique_emitters)}")
        
        # Check if triangulated emitter locations are available
        if 'emitter_lat' in df.columns and 'emitter_lon' in df.columns:
            print("\n=== TRIANGULATED EMITTER LOCATIONS ===")
            for emitter_id in sorted(unique_emitters):
                emitter_data = df[df[cluster_col] == emitter_id]
                # Get unique emitter location (should be same for all observations in cluster)
                emitter_lat = emitter_data['emitter_lat'].iloc[0]
                emitter_lon = emitter_data['emitter_lon'].iloc[0]
                num_observations = len(emitter_data)
                print(f"Emitter {emitter_id}: Lat {emitter_lat:.6f}, Lon {emitter_lon:.6f} ({num_observations} observations)")
        
        elif 'emitter_x' in df.columns and 'emitter_y' in df.columns:
            print("\n=== TRIANGULATED EMITTER LOCATIONS (X,Y coordinates) ===")
            for emitter_id in sorted(unique_emitters):
                emitter_data = df[df[cluster_col] == emitter_id]
                emitter_x = emitter_data['emitter_x'].iloc[0]
                emitter_y = emitter_data['emitter_y'].iloc[0]
                num_observations = len(emitter_data)
                print(f"Emitter {emitter_id}: X {emitter_x:.2f}m, Y {emitter_y:.2f}m ({num_observations} observations)")
        
        else:
            print("\n=== CLUSTER CENTROIDS (Aircraft Observation Positions) ===")
            # Fallback to showing cluster centroids based on aircraft positions
            for emitter_id in sorted(unique_emitters):
                emitter_data = df[df[cluster_col] == emitter_id]
                
                # Use case-insensitive column matching
                lat_cols = [col for col in df.columns if col.lower() in ['lat', 'latitude']]
                lon_cols = [col for col in df.columns if col.lower() in ['lon', 'longitude', 'long']]
                
                if lat_cols and lon_cols:
                    avg_lat = emitter_data[lat_cols[0]].mean()
                    avg_lon = emitter_data[lon_cols[0]].mean()
                    num_observations = len(emitter_data)
                    print(f"Emitter {emitter_id}: ({avg_lat:.6f}, {avg_lon:.6f}) - {num_observations} observations")
                else:
                    print(f"Emitter {emitter_id}: {len(emitter_data)} observations (no location data)")
        
        # Show frequency distribution
        print(f"\n=== EMITTER CLUSTER SIZES ===")
        cluster_sizes = df[cluster_col].value_counts().sort_index()
        for emitter_id, count in cluster_sizes.items():
            if emitter_id != -1:  # Skip noise
                print(f"Emitter {emitter_id}: {count} observations")
        
        # Show noise points
        noise_points = len(df[df[cluster_col] == -1])
        if noise_points > 0:
            print(f"\nNoise points (unclustered): {noise_points}")
            
    except FileNotFoundError:
        print("Error: outputs/train_clustered.csv not found. Please run the pipeline first.")
    except Exception as e:
        print(f"Error reading results: {e}")

if __name__ == "__main__":
    print_emitter_locations()
