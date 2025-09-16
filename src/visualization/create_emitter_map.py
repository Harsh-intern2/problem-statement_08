import pandas as pd
import folium
import numpy as np
from folium import plugins

def create_emitter_map():
    """
    Create an interactive map showing:
    1. Aircraft flight paths (observations)
    2. Triangulated emitter locations
    3. Uncertainty areas around emitters
    """
    try:
        # Read the clustered results
        df = pd.read_csv('outputs/train_clustered.csv')
        
        # Get cluster column
        cluster_col = None
        for col in df.columns:
            if col.lower() in ['cluster', 'emitter_label', 'label']:
                cluster_col = col
                break
        
        if cluster_col is None:
            print("Error: No cluster column found")
            return
        
        # Filter out noise points
        clustered_df = df[df[cluster_col] != -1]
        
        if len(clustered_df) == 0:
            print("No clustered data found")
            return
        
        # Calculate map center
        center_lat = clustered_df['Lat'].mean()
        center_lon = clustered_df['Lon'].mean()
        
        # Create base map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=8,
            tiles='OpenStreetMap'
        )
        
        # Color map for different emitters
        colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 'beige', 'darkblue', 'darkgreen']
        
        unique_emitters = sorted(clustered_df[cluster_col].unique())
        
        # Plot aircraft observation paths for each emitter
        for i, emitter_id in enumerate(unique_emitters):
            color = colors[i % len(colors)]
            emitter_data = clustered_df[clustered_df[cluster_col] == emitter_id]
            
            # Plot aircraft observation points
            for _, obs in emitter_data.iterrows():
                folium.CircleMarker(
                    location=[obs['Lat'], obs['Lon']],
                    radius=2,
                    popup=f"Emitter {emitter_id} observation<br>Bearing: {obs['aoa']:.1f}°<br>Freq: {obs['frequency']:.1f} MHz",
                    color=color,
                    fillColor=color,
                    fillOpacity=0.6,
                    weight=1
                ).add_to(m)
            
            # Plot triangulated emitter location
            if 'emitter_lat' in df.columns and 'emitter_lon' in df.columns:
                emitter_lat = emitter_data['emitter_lat'].iloc[0]
                emitter_lon = emitter_data['emitter_lon'].iloc[0]
                
                # Large marker for emitter location
                folium.Marker(
                    location=[emitter_lat, emitter_lon],
                    popup=f"<b>Emitter {emitter_id}</b><br>Triangulated Location<br>Lat: {emitter_lat:.6f}<br>Lon: {emitter_lon:.6f}<br>Observations: {len(emitter_data)}",
                    icon=folium.Icon(color='white', icon_color=color, icon='broadcast-tower', prefix='fa')
                ).add_to(m)
                
                # Add uncertainty circle (estimated 1km radius)
                folium.Circle(
                    location=[emitter_lat, emitter_lon],
                    radius=1000,  # 1km uncertainty radius
                    popup=f"Emitter {emitter_id} uncertainty area",
                    color=color,
                    fillColor=color,
                    fillOpacity=0.1,
                    weight=2,
                    dashArray='5, 5'
                ).add_to(m)
                
                # Draw lines from aircraft observations to emitter
                sample_size = min(50, len(emitter_data))  # Limit lines to avoid clutter
                sample_obs = emitter_data.sample(n=sample_size, random_state=42)
                
                for _, obs in sample_obs.iterrows():
                    folium.PolyLine(
                        locations=[[obs['Lat'], obs['Lon']], [emitter_lat, emitter_lon]],
                        color=color,
                        weight=1,
                        opacity=0.3,
                        popup=f"Bearing line from aircraft to Emitter {emitter_id}"
                    ).add_to(m)
        
        # Add legend
        legend_html = '''
        <div style="position: fixed; 
                    bottom: 50px; left: 50px; width: 200px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <h4>Legend</h4>
        <i class="fa fa-circle" style="color:red"></i> Aircraft Observations<br>
        <i class="fa fa-broadcast-tower" style="color:black"></i> Triangulated Emitters<br>
        <i class="fa fa-circle-o" style="color:black"></i> Uncertainty Areas<br>
        <hr>Total Emitters: ''' + str(len(unique_emitters)) + '''
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))
        
        # Add measurement plugin
        plugins.MeasureControl(primary_length_unit='kilometers').add_to(m)
        
        # Save map
        output_path = 'outputs/emitter_map.html'
        m.save(output_path)
        print(f"Interactive map saved to {output_path}")
        print(f"Map shows {len(unique_emitters)} triangulated emitters")
        
        # Print summary
        print("\n=== EMITTER SUMMARY ===")
        for emitter_id in unique_emitters:
            emitter_data = clustered_df[clustered_df[cluster_col] == emitter_id]
            if 'emitter_lat' in df.columns and 'emitter_lon' in df.columns:
                emitter_lat = emitter_data['emitter_lat'].iloc[0]
                emitter_lon = emitter_data['emitter_lon'].iloc[0]
                print(f"Emitter {emitter_id}: ({emitter_lat:.6f}, {emitter_lon:.6f}) - {len(emitter_data)} observations")
                
    except FileNotFoundError:
        print("Error: outputs/train_clustered.csv not found. Please run the pipeline first.")
    except Exception as e:
        print(f"Error creating map: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_emitter_map()