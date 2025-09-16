import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def analyze_mock_data_for_emitters():
    """
    Deep analysis of mock data to determine how many distinct emitters should be detected.
    """
    # Load the raw mock data
    df = pd.read_csv('data/MockUp-Dist-2.csv')
    print('=== MOCK DATA ANALYSIS FOR EMITTER IDENTIFICATION ===')
    print(f'Total observations: {len(df)}')
    print()

    # Analyze frequency distribution
    print('=== FREQUENCY ANALYSIS ===')
    freq_counts = df['Freq(MHZ)'].value_counts().sort_index()
    print(f'Unique frequencies: {len(freq_counts)}')
    print(f'Frequency range: {df["Freq(MHZ)"].min()} - {df["Freq(MHZ)"].max()} MHz')
    print('Most common frequencies:')
    print(freq_counts.head(10))
    print()

    # Analyze PRI patterns
    print('=== PRI ANALYSIS ===')
    pri_counts = df['PRI(usec)'].value_counts().sort_index()
    print(f'Unique PRI values: {len(pri_counts)}')
    print(f'PRI range: {df["PRI(usec)"].min()} - {df["PRI(usec)"].max()} μsec')
    print('Most common PRI values:')
    print(pri_counts.head(10))
    print()

    # Look for distinct signal signatures (freq + PRI combinations)
    print('=== SIGNAL SIGNATURES (Freq + PRI combinations) ===')
    signatures = df.groupby(['Freq(MHZ)', 'PRI(usec)']).size().sort_values(ascending=False)
    print(f'Unique signal signatures: {len(signatures)}')
    print('Top 20 most frequent signatures:')
    for i, ((freq, pri), count) in enumerate(signatures.head(20).items()):
        print(f'{i+1:2d}. Freq={freq:4d} MHz, PRI={pri:4d} μs → {count:4d} observations')
    print()

    # Analyze pulse width patterns
    print('=== PULSE WIDTH ANALYSIS ===')
    pw_counts = df['PW(usec)'].value_counts().sort_index()
    print(f'Unique pulse widths: {len(pw_counts)}')
    print(f'Pulse width range: {df["PW(usec)"].min()} - {df["PW(usec)"].max()} μsec')
    print('Most common pulse widths:')
    print(pw_counts.head(10))
    print()

    # Look for distinct emitter profiles (Freq + PRI + PW)
    print('=== COMPLETE EMITTER PROFILES (Freq + PRI + PW) ===')
    profiles = df.groupby(['Freq(MHZ)', 'PRI(usec)', 'PW(usec)']).size().sort_values(ascending=False)
    print(f'Unique complete profiles: {len(profiles)}')
    print('Top 15 emitter profiles:')
    for i, ((freq, pri, pw), count) in enumerate(profiles.head(15).items()):
        print(f'{i+1:2d}. F={freq:4d}MHz, PRI={pri:4d}μs, PW={pw:6.1f}μs → {count:3d} obs')
    print()

    # Analyze geographic distribution
    print('=== GEOGRAPHIC DISTRIBUTION ===')
    print(f'Latitude range: {df["Lat"].min():.4f} to {df["Lat"].max():.4f}')
    print(f'Longitude range: {df["Lon"].min():.4f} to {df["Lon"].max():.4f}')
    print(f'Unique lat positions: {len(df["Lat"].unique())}')
    print(f'Unique lon positions: {len(df["Lon"].unique())}')
    print()

    # Analyze quality factor distribution
    print('=== SIGNAL QUALITY DISTRIBUTION ===')
    quality_counts = df['DF_Q'].value_counts().sort_index()
    print('Quality factor distribution:')
    for q, count in quality_counts.items():
        print(f'  Quality {q}: {count:5d} observations ({count/len(df)*100:.1f}%)')
    print()

    # Try to identify distinct emitter groups by clustering similar signatures
    print('=== POTENTIAL EMITTER GROUPS ===')
    
    # Group by frequency ranges (assuming emitters have consistent freq patterns)
    freq_ranges = [
        (1000, 1100),  # Low band
        (1100, 2000),  # Mid band  
        (2000, 3000),  # High band
        (3000, 4000),  # Very high band
        (4000, 5000),  # Ultra high band
    ]
    
    for i, (freq_min, freq_max) in enumerate(freq_ranges):
        subset = df[(df['Freq(MHZ)'] >= freq_min) & (df['Freq(MHZ)'] < freq_max)]
        if len(subset) > 0:
            unique_sigs = subset.groupby(['Freq(MHZ)', 'PRI(usec)']).size()
            print(f'Frequency band {freq_min}-{freq_max} MHz: {len(subset)} obs, {len(unique_sigs)} signatures')
    
    print()
    
    # Estimate number of emitters based on signature clustering
    print('=== EMITTER COUNT ESTIMATION ===')
    
    # Method 1: Count signatures with >50 observations (likely persistent emitters)
    major_signatures = signatures[signatures >= 50]
    print(f'Method 1 - Major signatures (≥50 obs): {len(major_signatures)} potential emitters')
    
    # Method 2: Count signatures with >100 observations (very confident emitters)
    very_major_signatures = signatures[signatures >= 100] 
    print(f'Method 2 - Very major signatures (≥100 obs): {len(very_major_signatures)} potential emitters')
    
    # Method 3: Look at frequency clustering
    freq_groups = df.groupby('Freq(MHZ)').size()
    major_freq_groups = freq_groups[freq_groups >= 100]
    print(f'Method 3 - Major frequency groups (≥100 obs): {len(major_freq_groups)} potential emitters')
    
    print()
    print('=== RECOMMENDATION ===')
    estimated_emitters = len(very_major_signatures)
    print(f'Based on analysis, estimated number of emitters: {estimated_emitters}')
    print('Current pipeline only found 2 emitters - clustering parameters need adjustment!')
    
    return signatures, profiles, estimated_emitters

if __name__ == "__main__":
    signatures, profiles, estimated = analyze_mock_data_for_emitters()