import pandas as pd
import json

def create_emitter_comparison_dashboard():
    """
    Create a comprehensive dashboard comparing expected vs detected emitters
    based on mock data analysis.
    """
    
    # Load the results
    df = pd.read_csv('outputs/train_clustered.csv')
    clustered_df = df[df['cluster'] != -1]
    
    # Analyze mock data expectations
    raw_df = pd.read_csv('data/MockUp-Dist-2.csv')
    
    # Rename columns for analysis
    col_map = {
        'Freq(MHZ)': 'frequency',
        'PRI(usec)': 'PRI',
        'PW(usec)': 'pulse_width',
        'Angle': 'aoa',
        'DF_Q': 'df_quality'
    }
    for old, new in col_map.items():
        if old in raw_df.columns:
            raw_df = raw_df.rename(columns={old: new})
    
    # Get major signal signatures from mock data
    signatures = raw_df.groupby(['frequency', 'PRI', 'pulse_width']).size().sort_values(ascending=False)
    major_signatures = signatures[signatures >= 90]  # Major emitters with 90+ observations
    
    print("=" * 80)
    print("🎯 EMITTER DETECTION VALIDATION DASHBOARD")
    print("=" * 80)
    
    print(f"\n📊 MOCK DATA ANALYSIS:")
    print(f"   • Total observations: {len(raw_df):,}")
    print(f"   • Unique signal signatures: {len(signatures):,}")
    print(f"   • Major signatures (≥90 obs): {len(major_signatures)}")
    print(f"   • Expected emitters: {len(major_signatures)}")
    
    print(f"\n🎯 PIPELINE RESULTS:")
    print(f"   • Total observations processed: {len(df):,}")
    print(f"   • Successfully clustered: {len(clustered_df):,} ({len(clustered_df)/len(df)*100:.1f}%)")
    print(f"   • Emitters detected: {len(clustered_df['cluster'].unique())}")
    print(f"   • Noise points: {len(df) - len(clustered_df):,}")
    
    print(f"\n✅ VALIDATION STATUS:")
    expected_count = len(major_signatures)
    detected_count = len(clustered_df['cluster'].unique())
    
    if detected_count >= expected_count * 0.8:  # Within 80% of expected
        status = "✅ EXCELLENT"
        color = "🟢"
    elif detected_count >= expected_count * 0.6:  # Within 60% of expected
        status = "⚠️ GOOD"
        color = "🟡"
    else:
        status = "❌ NEEDS IMPROVEMENT"
        color = "🔴"
    
    print(f"   {color} Detection Accuracy: {status}")
    print(f"   Expected: {expected_count} emitters")
    print(f"   Detected: {detected_count} emitters")
    print(f"   Success Rate: {min(100, detected_count/expected_count*100):.1f}%")
    
    print(f"\n📍 DETAILED EMITTER COMPARISON:")
    print("-" * 60)
    
    # Show expected major signatures
    print(f"\n🔍 EXPECTED MAJOR EMITTERS (from mock data):")
    for i, ((freq, pri, pw), count) in enumerate(major_signatures.items(), 1):
        emitter_type = "L-Band" if freq < 1500 else "S-Band" if freq < 2500 else "C-Band" if freq < 4000 else "X-Band"
        print(f"   {i}. {freq:4.0f} MHz, {pri:4.0f} μs PRI, {pw:5.1f} μs PW → {count:4d} obs ({emitter_type})")
    
    # Show detected emitters
    print(f"\n🎯 DETECTED EMITTERS (pipeline results):")
    unique_emitters = sorted(clustered_df['cluster'].unique())
    
    for emitter_id in unique_emitters:
        emitter_data = clustered_df[clustered_df['cluster'] == emitter_id]
        
        freq_mean = emitter_data['frequency'].mean()
        pri_mean = emitter_data['PRI'].mean()
        pw_mean = emitter_data['pulse_width'].mean()
        count = len(emitter_data)
        
        emitter_lat = emitter_data['emitter_lat'].iloc[0]
        emitter_lon = emitter_data['emitter_lon'].iloc[0]
        
        emitter_type = "L-Band" if freq_mean < 1500 else "S-Band" if freq_mean < 2500 else "C-Band" if freq_mean < 4000 else "X-Band"
        
        print(f"   {emitter_id}. {freq_mean:4.0f} MHz, {pri_mean:4.0f} μs PRI, {pw_mean:5.1f} μs PW → {count:4d} obs ({emitter_type})")
        print(f"      📍 Location: ({emitter_lat:.6f}, {emitter_lon:.6f})")
    
    # Analysis of signal characteristics
    print(f"\n📡 SIGNAL CHARACTERISTIC ANALYSIS:")
    print("-" * 60)
    
    # Frequency band distribution
    freq_bands = {
        'L-Band (1000-1500 MHz)': len(clustered_df[(clustered_df['frequency'] >= 1000) & (clustered_df['frequency'] < 1500)]),
        'S-Band (1500-2500 MHz)': len(clustered_df[(clustered_df['frequency'] >= 1500) & (clustered_df['frequency'] < 2500)]),
        'C-Band (2500-4000 MHz)': len(clustered_df[(clustered_df['frequency'] >= 2500) & (clustered_df['frequency'] < 4000)]),
        'X-Band (4000+ MHz)': len(clustered_df[clustered_df['frequency'] >= 4000])
    }
    
    print("Frequency Band Distribution:")
    for band, count in freq_bands.items():
        if count > 0:
            percentage = count / len(clustered_df) * 100
            print(f"   • {band}: {count:4d} obs ({percentage:5.1f}%)")
    
    # Geographic distribution
    print(f"\nGeographic Distribution:")
    lat_range = clustered_df['emitter_lat'].max() - clustered_df['emitter_lat'].min()
    lon_range = clustered_df['emitter_lon'].max() - clustered_df['emitter_lon'].min()
    print(f"   • Latitude span: {lat_range:.4f}° ({lat_range*111:.1f} km)")
    print(f"   • Longitude span: {lon_range:.4f}° ({lon_range*111:.1f} km)")
    
    # Calculate emitter separations
    unique_emitters = sorted(clustered_df['cluster'].unique())
    if len(unique_emitters) > 1:
        from geopy.distance import geodesic
        print(f"\nEmitter Separations:")
        for i in range(len(unique_emitters)):
            for j in range(i+1, len(unique_emitters)):
                emitter1_data = clustered_df[clustered_df['cluster'] == unique_emitters[i]]
                emitter2_data = clustered_df[clustered_df['cluster'] == unique_emitters[j]]
                
                pos1 = (emitter1_data['emitter_lat'].iloc[0], emitter1_data['emitter_lon'].iloc[0])
                pos2 = (emitter2_data['emitter_lat'].iloc[0], emitter2_data['emitter_lon'].iloc[0])
                
                distance = geodesic(pos1, pos2).kilometers
                print(f"   • Emitter {unique_emitters[i]} ↔ Emitter {unique_emitters[j]}: {distance:.1f} km")
    
    print(f"\n🗂️ OUTPUT FILES GENERATED:")
    print(f"   📄 Data: outputs/train_clustered.csv")
    print(f"   🗺️ Basic Map: outputs/emitter_map.html")
    print(f"   🎯 Enhanced UI: outputs/enhanced_emitter_ui.html")
    
    print(f"\n🔧 ALGORITHM PARAMETERS USED:")
    print(f"   • Clustering: DBSCAN (eps=0.06, min_samples=15)")
    print(f"   • Features: frequency, PRI, pulse_width, bearing_angle (normalized)")
    print(f"   • Geolocation: Weighted least squares triangulation")
    print(f"   • Quality Filter: DF_Q ≥ 3")
    
    print("=" * 80)
    
    return {
        'expected_emitters': len(major_signatures),
        'detected_emitters': detected_count,
        'success_rate': min(100, detected_count/expected_count*100),
        'clustered_observations': len(clustered_df),
        'total_observations': len(df)
    }

if __name__ == "__main__":
    results = create_emitter_comparison_dashboard()