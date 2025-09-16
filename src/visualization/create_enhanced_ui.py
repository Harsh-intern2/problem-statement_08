import pandas as pd
import folium
import numpy as np
from folium import plugins
import json

def create_enhanced_emitter_ui():
    """
    Create an enhanced interactive UI similar to the target display shown,
    with detailed popup information for each triangulated emitter.
    """
    try:
        # Read the clustered results
        df = pd.read_csv('outputs/train_clustered.csv')
        
        # Get cluster column
        cluster_col = 'cluster'
        
        # Filter out noise points
        clustered_df = df[df[cluster_col] != -1]
        
        if len(clustered_df) == 0:
            print("No clustered data found")
            return
        
        # Calculate map center
        center_lat = clustered_df['Lat'].mean()
        center_lon = clustered_df['Lon'].mean()
        
        # Create base map with terrain tiles for better visibility
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=7,
            tiles='OpenStreetMap'
        )
        
        # Add satellite imagery layer
        folium.TileLayer(
            tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
            attr='Esri',
            name='Satellite',
            overlay=False,
            control=True
        ).add_to(m)
        
        # Color scheme for different emitters
        emitter_colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 'darkblue', 'darkgreen', 'cadetblue']
        
        unique_emitters = sorted(clustered_df[cluster_col].unique())
        
        print(f"Creating enhanced UI for {len(unique_emitters)} emitters...")
        
        # Plot each emitter with enhanced styling
        for i, emitter_id in enumerate(unique_emitters):
            color = emitter_colors[i % len(emitter_colors)]
            emitter_data = clustered_df[clustered_df[cluster_col] == emitter_id]
            
            # Get triangulated emitter location
            emitter_lat = emitter_data['emitter_lat'].iloc[0]
            emitter_lon = emitter_data['emitter_lon'].iloc[0]
            
            # Calculate emitter characteristics
            freq_mean = emitter_data['frequency'].mean()
            freq_std = emitter_data['frequency'].std()
            pri_mean = emitter_data['PRI'].mean()
            pri_std = emitter_data['PRI'].std()
            pw_mean = emitter_data['pulse_width'].mean()
            pw_std = emitter_data['pulse_width'].std()
            num_observations = len(emitter_data)
            
            # Determine emitter type based on frequency
            if freq_mean < 1500:
                emitter_type = "L-Band Radar"
                type_color = "#FF6B6B"
            elif freq_mean < 2500:
                emitter_type = "S-Band Radar" 
                type_color = "#4ECDC4"
            elif freq_mean < 4000:
                emitter_type = "C-Band Radar"
                type_color = "#45B7D1"
            else:
                emitter_type = "X-Band Radar"
                type_color = "#96CEB4"
            
            # Create detailed popup HTML similar to the target display
            popup_html = f"""
            <div style="width: 300px; font-family: Arial, sans-serif;">
                <div style="background: {type_color}; color: white; padding: 10px; margin: -10px -10px 10px -10px; border-radius: 5px 5px 0 0;">
                    <h3 style="margin: 0; font-size: 16px;">🎯 TRIANGULATED EMITTER {emitter_id}</h3>
                </div>
                
                <div style="padding: 5px 0;">
                    <h4 style="margin: 5px 0; color: #333;">📍 Location:</h4>
                    <p style="margin: 2px 0; font-size: 13px;">
                        <strong>Lat:</strong> {emitter_lat:.6f}°<br>
                        <strong>Lon:</strong> {emitter_lon:.6f}°
                    </p>
                </div>
                
                <div style="padding: 5px 0;">
                    <h4 style="margin: 5px 0; color: #333;">📡 Signal Parameters:</h4>
                    <p style="margin: 2px 0; font-size: 13px;">
                        <strong>Frequency:</strong> {freq_mean:.1f} ± {freq_std:.1f} MHz<br>
                        <strong>PRI:</strong> {pri_mean:.1f} ± {pri_std:.1f} μsec<br>
                        <strong>Pulse Width:</strong> {pw_mean:.1f} ± {pw_std:.1f} μsec
                    </p>
                </div>
                
                <div style="padding: 5px 0;">
                    <h4 style="margin: 5px 0; color: #333;">ℹ️ Classification:</h4>
                    <p style="margin: 2px 0; font-size: 13px;">
                        <span style="background: {type_color}; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px;">
                            <strong>{emitter_type}</strong>
                        </span>
                    </p>
                </div>
                
                <div style="padding: 5px 0;">
                    <h4 style="margin: 5px 0; color: #333;">📊 Detection Stats:</h4>
                    <p style="margin: 2px 0; font-size: 13px;">
                        <strong>Observations:</strong> {num_observations}<br>
                        <strong>Confidence:</strong> {'High' if num_observations > 100 else 'Medium' if num_observations > 20 else 'Low'}
                    </p>
                </div>
            </div>
            """
            
            # Create custom icon similar to the target markers
            icon_html = f"""
            <div style="
                background-color: {color}; 
                border: 3px solid white; 
                border-radius: 50%; 
                width: 25px; 
                height: 25px; 
                display: flex; 
                align-items: center; 
                justify-content: center;
                box-shadow: 0 2px 4px rgba(0,0,0,0.3);
            ">
                <div style="
                    color: white; 
                    font-weight: bold; 
                    font-size: 12px;
                ">
                    {emitter_id}
                </div>
            </div>
            """
            
            # Add main emitter marker
            folium.Marker(
                location=[emitter_lat, emitter_lon],
                popup=folium.Popup(popup_html, max_width=320),
                icon=folium.DivIcon(
                    html=icon_html,
                    icon_size=(25, 25),
                    icon_anchor=(12, 12)
                )
            ).add_to(m)
            
            # Add uncertainty circle
            folium.Circle(
                location=[emitter_lat, emitter_lon],
                radius=1000,  # 1km uncertainty
                popup=f"Emitter {emitter_id} - 1km uncertainty zone",
                color=color,
                fillColor=color,
                fillOpacity=0.1,
                weight=2,
                dashArray='5, 5'
            ).add_to(m)
            
            # Add some sample aircraft observation points (subset for performance)
            sample_size = min(20, len(emitter_data))
            sample_obs = emitter_data.sample(n=sample_size, random_state=42)
            
            for _, obs in sample_obs.iterrows():
                # Small aircraft observation markers
                folium.CircleMarker(
                    location=[obs['Lat'], obs['Lon']],
                    radius=3,
                    popup=f"""
                    <b>Aircraft Observation</b><br>
                    For Emitter {emitter_id}<br>
                    Bearing: {obs['aoa']:.1f}°<br>
                    Frequency: {obs['frequency']:.1f} MHz<br>
                    Quality: {obs['df_quality']}
                    """,
                    color=color,
                    fillColor=color,
                    fillOpacity=0.7,
                    weight=1
                ).add_to(m)
                
                # Bearing line from aircraft to emitter
                folium.PolyLine(
                    locations=[[obs['Lat'], obs['Lon']], [emitter_lat, emitter_lon]],
                    color=color,
                    weight=1,
                    opacity=0.4,
                    dashArray='2, 4'
                ).add_to(m)
        
        # Add enhanced legend
        legend_html = f'''
        <div style="
            position: fixed; 
            bottom: 20px; left: 20px; 
            width: 280px; 
            background-color: white; 
            border: 2px solid #ccc; 
            border-radius: 8px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
            z-index: 9999; 
            font-family: Arial, sans-serif;
            font-size: 12px; 
            padding: 15px;
        ">
            <h3 style="margin: 0 0 10px 0; color: #333; border-bottom: 1px solid #ddd; padding-bottom: 5px;">
                🎯 Emitter Detection Results
            </h3>
            
            <div style="margin: 8px 0;">
                <div style="display: inline-block; width: 15px; height: 15px; background: #ff4444; border-radius: 50%; margin-right: 8px;"></div>
                <strong>Triangulated Emitters</strong> ({len(unique_emitters)} detected)
            </div>
            
            <div style="margin: 8px 0;">
                <div style="display: inline-block; width: 15px; height: 15px; background: #4444ff; border-radius: 50%; margin-right: 8px; opacity: 0.7;"></div>
                Aircraft Observations
            </div>
            
            <div style="margin: 8px 0;">
                <div style="display: inline-block; width: 15px; height: 2px; background: #666; margin-right: 8px; border: 1px dashed #999;"></div>
                Bearing Lines
            </div>
            
            <div style="margin: 8px 0;">
                <div style="display: inline-block; width: 15px; height: 15px; border: 2px dashed #666; border-radius: 50%; margin-right: 8px;"></div>
                Uncertainty Zones (1km)
            </div>
            
            <hr style="margin: 10px 0; border: none; border-top: 1px solid #ddd;">
            
            <div style="font-size: 11px; color: #666;">
                <strong>Total Observations:</strong> {len(df):,}<br>
                <strong>Clustered:</strong> {len(clustered_df):,} ({len(clustered_df)/len(df)*100:.1f}%)<br>
                <strong>Algorithm:</strong> DBSCAN + Triangulation
            </div>
        </div>
        '''
        
        m.get_root().html.add_child(folium.Element(legend_html))
        
        # Add measurement control
        plugins.MeasureControl(primary_length_unit='kilometers').add_to(m)
        
        # Add fullscreen button
        plugins.Fullscreen().add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Save enhanced map
        output_path = 'outputs/enhanced_emitter_ui.html'
        m.save(output_path)
        
        print(f"✅ Enhanced emitter UI saved to: {output_path}")
        print(f"📍 Map shows {len(unique_emitters)} triangulated emitters with detailed popups")
        print(f"🎯 Similar to target display with location, signal parameters, and classification")
        
        # Print summary of detected emitters
        print(f"\n=== DETECTED EMITTERS SUMMARY ===")
        for i, emitter_id in enumerate(unique_emitters):
            emitter_data = clustered_df[clustered_df[cluster_col] == emitter_id]
            emitter_lat = emitter_data['emitter_lat'].iloc[0]
            emitter_lon = emitter_data['emitter_lon'].iloc[0]
            freq_mean = emitter_data['frequency'].mean()
            num_obs = len(emitter_data)
            
            emitter_type = "L-Band" if freq_mean < 1500 else "S-Band" if freq_mean < 2500 else "C-Band" if freq_mean < 4000 else "X-Band"
            
            print(f"Emitter {emitter_id}: ({emitter_lat:.6f}, {emitter_lon:.6f}) - {emitter_type} Radar - {num_obs} obs")
        
        return output_path
        
    except Exception as e:
        print(f"Error creating enhanced UI: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_enhanced_emitter_ui()