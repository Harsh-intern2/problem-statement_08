# Interactive map and error report for emitter location validation
import pandas as pd
import folium
from folium.plugins import MarkerCluster
import numpy as np

def plot_emitters_on_map(df, lat_col='Lat', lon_col='Lon', label_col='emitter_label', true_lat_col=None, true_lon_col=None, output_path='outputs/emitter_map.html'):
    # Center map on mean location
    center_lat = df[lat_col].mean()
    center_lon = df[lon_col].mean()
    m = folium.Map(location=[center_lat, center_lon], zoom_start=10)
    cluster = MarkerCluster().add_to(m)
    for _, row in df.iterrows():
        folium.Marker(
            location=[row[lat_col], row[lon_col]],
            popup=f"Emitter: {row[label_col]}"
        ).add_to(cluster)
    # Optionally plot true emitter locations
    if true_lat_col and true_lon_col:
        for _, row in df.drop_duplicates([true_lat_col, true_lon_col]).iterrows():
            folium.CircleMarker(
                location=[row[true_lat_col], row[true_lon_col]],
                radius=8, color='red', fill=True, fill_opacity=0.7,
                popup="True Emitter"
            ).add_to(m)
    m.save(output_path)
    print(f"Map saved to {output_path}")

# Error report
from src.tests.evaluate import evaluate_bearing

def generate_error_report(df, output_path='outputs/error_report.txt'):
    if 'true_bearing' in df.columns and 'Angle' in df.columns:
        mean_error = evaluate_bearing(df['true_bearing'].values, df['Angle'].values)
        with open(output_path, 'w') as f:
            f.write(f"Mean bearing error: {mean_error:.2f} degrees\n")
        print(f"Error report saved to {output_path}")
    else:
        print("true_bearing or Angle column missing for error report.")
