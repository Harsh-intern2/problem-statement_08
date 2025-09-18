# Validation script to verify enhanced pipeline results
import pandas as pd
import numpy as np

def validate_results():
    """Validate the enhanced pipeline results"""
    
    print("🔍 ENHANCED PIPELINE VALIDATION")
    print("=" * 50)
    
    # Load results
    df = pd.read_csv("outputs/train_clustered.csv")
    
    # Get unique clusters (excluding noise)
    unique_clusters = df[df['cluster'] != -1]['cluster'].unique()
    
    print(f"✅ Total emitters detected: {len(unique_clusters)}")
    
    # Analyze each emitter
    emitters = []
    for cluster_id in sorted(unique_clusters):
        cluster_data = df[df['cluster'] == cluster_id]
        freq_mean = cluster_data['frequency'].mean()
        count = len(cluster_data)
        lat = cluster_data['emitter_lat'].iloc[0]
        lon = cluster_data['emitter_lon'].iloc[0]
        
        # Determine frequency band
        if freq_mean < 2000:
            band = "L-Band"
        elif freq_mean < 4000:
            band = "S-Band"
        else:
            band = "C-Band"
            
        emitters.append({
            'Emitter': cluster_id,
            'Frequency': freq_mean,
            'Band': band,
            'Observations': count,
            'Latitude': lat,
            'Longitude': lon
        })
    
    emitters_df = pd.DataFrame(emitters)
    
    # Display results sorted by frequency
    print("\n📊 EMITTER FREQUENCY ANALYSIS")
    print("-" * 50)
    for _, emitter in emitters_df.sort_values('Frequency').iterrows():
        print(f"Emitter {int(emitter['Emitter'])}: {emitter['Frequency']:.1f} MHz ({emitter['Band']}) "
              f"- {emitter['Observations']} obs")
    
    # Band summary
    l_band = emitters_df[emitters_df['Band'] == 'L-Band']
    s_band = emitters_df[emitters_df['Band'] == 'S-Band']
    c_band = emitters_df[emitters_df['Band'] == 'C-Band']
    
    print(f"\n🎯 FREQUENCY BAND DISTRIBUTION")
    print("-" * 50)
    print(f"L-Band (1-2 GHz): {len(l_band)} emitters")
    if len(l_band) > 0:
        for _, emitter in l_band.iterrows():
            print(f"  └─ {emitter['Frequency']:.1f} MHz")
            
    print(f"S-Band (2-4 GHz): {len(s_band)} emitters")
    if len(s_band) > 0:
        s_sorted = s_band.sort_values('Frequency')
        for _, emitter in s_sorted.iterrows():
            print(f"  └─ {emitter['Frequency']:.1f} MHz")
            
    print(f"C-Band (4-8 GHz): {len(c_band)} emitters")
    
    # Geographic distribution
    print(f"\n🗺️ GEOGRAPHIC DISTRIBUTION")
    print("-" * 50)
    print(f"Latitude range: {emitters_df['Latitude'].min():.3f} to {emitters_df['Latitude'].max():.3f}")
    print(f"Longitude range: {emitters_df['Longitude'].min():.3f} to {emitters_df['Longitude'].max():.3f}")
    
    # Validation status
    print(f"\n✅ VALIDATION SUMMARY")
    print("-" * 50)
    target_emitters = 10
    actual_emitters = len(unique_clusters)
    
    if actual_emitters == target_emitters:
        print(f"🎯 PERFECT: Detected exactly {target_emitters} emitters as required!")
    else:
        print(f"⚠️ WARNING: Expected {target_emitters} emitters, got {actual_emitters}")
    
    if len(l_band) >= 2:
        print(f"🎯 GOOD: L-Band visibility maintained ({len(l_band)} emitters)")
    else:
        print(f"⚠️ CONCERN: Limited L-Band visibility ({len(l_band)} emitters)")
        
    if len(s_band) <= 8:
        print(f"🎯 GOOD: S-Band clustering controlled ({len(s_band)} emitters)")
    else:
        print(f"⚠️ CONCERN: S-Band over-clustering ({len(s_band)} emitters)")
    
    print(f"\n🚀 Enhanced pipeline validation complete!")
    
    return emitters_df

if __name__ == "__main__":
    validate_results()