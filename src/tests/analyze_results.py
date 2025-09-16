import pandas as pd
import numpy as np
from geopy.distance import geodesic

def analyze_triangulation_results():
    """
    Analyze the triangulation results and show distance between emitters.
    """
    try:
        # Read the clustered results
        df = pd.read_csv('outputs/train_clustered.csv')
        
        # Get unique emitters
        unique_emitters = sorted(df[df['cluster'] != -1]['cluster'].unique())
        
        print("=== TRIANGULATION ANALYSIS ===")
        print(f"Total observations: {len(df)}")
        print(f"Total emitters detected: {len(unique_emitters)}")
        print()
        
        emitter_locations = []
        
        for emitter_id in unique_emitters:
            emitter_data = df[df['cluster'] == emitter_id]
            
            # Get triangulated emitter location
            emitter_lat = emitter_data['emitter_lat'].iloc[0]
            emitter_lon = emitter_data['emitter_lon'].iloc[0]
            emitter_locations.append((emitter_lat, emitter_lon))
            
            # Calculate spread of aircraft observations for this emitter
            obs_lats = emitter_data['Lat']
            obs_lons = emitter_data['Lon']
            
            # Calculate observation area (min/max bounds)
            lat_range = obs_lats.max() - obs_lats.min()
            lon_range = obs_lons.max() - obs_lons.min()
            
            # Calculate distances from emitter to observation points
            distances = []
            for _, obs in emitter_data.iterrows():
                dist = geodesic((emitter_lat, emitter_lon), (obs['Lat'], obs['Lon'])).kilometers
                distances.append(dist)
            
            avg_distance = np.mean(distances)
            min_distance = np.min(distances)
            max_distance = np.max(distances)
            
            print(f"Emitter {emitter_id}:")
            print(f"  Location: ({emitter_lat:.6f}, {emitter_lon:.6f})")
            print(f"  Observations: {len(emitter_data)}")
            print(f"  Observation area: {lat_range:.4f}° lat × {lon_range:.4f}° lon")
            print(f"  Distance from emitter to aircraft observations:")
            print(f"    Average: {avg_distance:.2f} km")
            print(f"    Range: {min_distance:.2f} - {max_distance:.2f} km")
            print()
        
        # Calculate distance between emitters
        if len(emitter_locations) > 1:
            print("=== EMITTER SEPARATION ===")
            for i in range(len(emitter_locations)):
                for j in range(i+1, len(emitter_locations)):
                    dist = geodesic(emitter_locations[i], emitter_locations[j]).kilometers
                    print(f"Distance between Emitter {unique_emitters[i]} and Emitter {unique_emitters[j]}: {dist:.2f} km")
        
        # Calculate clustering accuracy metrics
        print("\n=== CLUSTERING QUALITY ===")
        noise_points = len(df[df['cluster'] == -1])
        clustered_points = len(df[df['cluster'] != -1])
        print(f"Clustered observations: {clustered_points}")
        print(f"Noise points: {noise_points}")
        print(f"Clustering success rate: {(clustered_points/len(df)*100):.1f}%")
        
        # Show frequency and bearing characteristics per emitter
        print("\n=== EMITTER CHARACTERISTICS ===")
        for emitter_id in unique_emitters:
            emitter_data = df[df['cluster'] == emitter_id]
            
            freq_mean = emitter_data['frequency'].mean()
            freq_std = emitter_data['frequency'].std()
            
            pri_mean = emitter_data['PRI'].mean()
            pri_std = emitter_data['PRI'].std()
            
            aoa_mean = emitter_data['aoa'].mean()
            aoa_std = emitter_data['aoa'].std()
            
            print(f"Emitter {emitter_id}:")
            print(f"  Frequency: {freq_mean:.1f} ± {freq_std:.1f} MHz")
            print(f"  PRI: {pri_mean:.1f} ± {pri_std:.1f} μsec") 
            print(f"  Bearing angles: {aoa_mean:.1f} ± {aoa_std:.1f}°")
            print()
        
    except FileNotFoundError:
        print("Error: outputs/train_clustered.csv not found. Please run the pipeline first.")
    except Exception as e:
        print(f"Error analyzing results: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_triangulation_results()