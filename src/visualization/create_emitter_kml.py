import pandas as pd
import xml.etree.ElementTree as ET
from xml.dom import minidom

def create_emitter_kml():
    """
    Create a KML file showing the triangulated emitter locations,
    similar to the enhanced HTML UI but in KML format for Google Earth.
    """
    try:
        # Read the clustered results
        df = pd.read_csv('outputs/train_clustered.csv')
        
        # Filter out noise points
        clustered_df = df[df['cluster'] != -1]
        
        if len(clustered_df) == 0:
            print("No clustered data found")
            return
        
        # Create KML root element
        kml = ET.Element('kml', xmlns="http://www.opengis.net/kml/2.2")
        document = ET.SubElement(kml, 'Document')
        
        # Add document info
        name = ET.SubElement(document, 'name')
        name.text = "Triangulated Emitter Locations"
        
        description = ET.SubElement(document, 'description')
        description.text = f"""
        Enhanced Emitter Detection Results
        
        Total Emitters Detected: {len(clustered_df['cluster'].unique())}
        Total Observations: {len(df):,}
        Algorithm: DBSCAN + Triangulation
        Date: September 16, 2025
        
        Click on emitter placemarks for detailed information.
        """
        
        # Define styles for different emitter types
        styles = {
            'L-Band': {'color': 'ff0000ff', 'icon': 'http://maps.google.com/mapfiles/kml/shapes/target.png'},
            'S-Band': {'color': 'ff00ff00', 'icon': 'http://maps.google.com/mapfiles/kml/shapes/target.png'},
            'C-Band': {'color': 'ffff0000', 'icon': 'http://maps.google.com/mapfiles/kml/shapes/target.png'},
            'X-Band': {'color': 'ff00ffff', 'icon': 'http://maps.google.com/mapfiles/kml/shapes/target.png'}
        }
        
        # Create styles
        for band, style_info in styles.items():
            style = ET.SubElement(document, 'Style', id=f'{band}Style')
            icon_style = ET.SubElement(style, 'IconStyle')
            color = ET.SubElement(icon_style, 'color')
            color.text = style_info['color']
            scale = ET.SubElement(icon_style, 'scale')
            scale.text = '1.2'
            icon = ET.SubElement(icon_style, 'Icon')
            href = ET.SubElement(icon, 'href')
            href.text = style_info['icon']
            
            # Label style
            label_style = ET.SubElement(style, 'LabelStyle')
            label_color = ET.SubElement(label_style, 'color')
            label_color.text = 'ffffffff'
            label_scale = ET.SubElement(label_style, 'scale')
            label_scale.text = '0.8'
        
        # Create folder for emitters
        emitter_folder = ET.SubElement(document, 'Folder')
        folder_name = ET.SubElement(emitter_folder, 'name')
        folder_name.text = "Triangulated Emitters"
        
        unique_emitters = sorted(clustered_df['cluster'].unique())
        
        print(f"Creating KML for {len(unique_emitters)} emitters...")
        
        # Process each emitter
        for emitter_id in unique_emitters:
            emitter_data = clustered_df[clustered_df['cluster'] == emitter_id]
            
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
            
            # Determine emitter type
            if freq_mean < 1500:
                emitter_type = "L-Band"
            elif freq_mean < 2500:
                emitter_type = "S-Band"
            elif freq_mean < 4000:
                emitter_type = "C-Band"
            else:
                emitter_type = "X-Band"
            
            # Confidence level
            if num_observations > 100:
                confidence = "High"
            elif num_observations > 20:
                confidence = "Medium"
            else:
                confidence = "Low"
            
            # Create placemark for emitter
            placemark = ET.SubElement(emitter_folder, 'Placemark')
            
            # Placemark name
            pm_name = ET.SubElement(placemark, 'name')
            pm_name.text = f"Emitter {emitter_id}"
            
            # Placemark description with detailed information
            pm_description = ET.SubElement(placemark, 'description')
            pm_description.text = f"""
            <![CDATA[
            <div style="font-family: Arial, sans-serif; width: 300px;">
                <h3 style="color: #333; margin: 0 0 10px 0; border-bottom: 2px solid #ddd; padding-bottom: 5px;">
                    🎯 Triangulated Emitter {emitter_id}
                </h3>
                
                <table style="width: 100%; font-size: 12px;">
                    <tr style="background: #f5f5f5;">
                        <td colspan="2" style="padding: 5px; font-weight: bold;">📍 Location</td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">Latitude:</td>
                        <td style="padding: 3px;"><strong>{emitter_lat:.6f}°</strong></td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">Longitude:</td>
                        <td style="padding: 3px;"><strong>{emitter_lon:.6f}°</strong></td>
                    </tr>
                    
                    <tr style="background: #f5f5f5;">
                        <td colspan="2" style="padding: 5px; font-weight: bold;">📡 Signal Parameters</td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">Frequency:</td>
                        <td style="padding: 3px;"><strong>{freq_mean:.1f} ± {freq_std:.1f} MHz</strong></td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">PRI:</td>
                        <td style="padding: 3px;"><strong>{pri_mean:.1f} ± {pri_std:.1f} μsec</strong></td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">Pulse Width:</td>
                        <td style="padding: 3px;"><strong>{pw_mean:.1f} ± {pw_std:.1f} μsec</strong></td>
                    </tr>
                    
                    <tr style="background: #f5f5f5;">
                        <td colspan="2" style="padding: 5px; font-weight: bold;">🏷️ Classification</td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">Type:</td>
                        <td style="padding: 3px;"><strong>{emitter_type} Radar</strong></td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">Observations:</td>
                        <td style="padding: 3px;"><strong>{num_observations}</strong></td>
                    </tr>
                    <tr>
                        <td style="padding: 3px;">Confidence:</td>
                        <td style="padding: 3px;"><strong>{confidence}</strong></td>
                    </tr>
                </table>
                
                <p style="font-size: 10px; color: #666; margin-top: 10px;">
                    Algorithm: DBSCAN + Triangulation<br>
                    Generated: September 16, 2025
                </p>
            </div>
            ]]>
            """
            
            # Style reference
            style_url = ET.SubElement(placemark, 'styleUrl')
            style_url.text = f'#{emitter_type}Style'
            
            # Point coordinates
            point = ET.SubElement(placemark, 'Point')
            coordinates = ET.SubElement(point, 'coordinates')
            coordinates.text = f"{emitter_lon},{emitter_lat},0"
            
            # Altitude mode
            altitude_mode = ET.SubElement(point, 'altitudeMode')
            altitude_mode.text = "clampToGround"
        
        # Create folder for uncertainty circles
        uncertainty_folder = ET.SubElement(document, 'Folder')
        uncertainty_name = ET.SubElement(uncertainty_folder, 'name')
        uncertainty_name.text = "Uncertainty Zones (1km radius)"
        
        # Add uncertainty circles for each emitter
        for emitter_id in unique_emitters:
            emitter_data = clustered_df[clustered_df['cluster'] == emitter_id]
            emitter_lat = emitter_data['emitter_lat'].iloc[0]
            emitter_lon = emitter_data['emitter_lon'].iloc[0]
            
            # Create circle placemark
            circle_placemark = ET.SubElement(uncertainty_folder, 'Placemark')
            circle_name = ET.SubElement(circle_placemark, 'name')
            circle_name.text = f"Emitter {emitter_id} - Uncertainty Zone"
            
            circle_description = ET.SubElement(circle_placemark, 'description')
            circle_description.text = f"1km uncertainty radius around Emitter {emitter_id}"
            
            # Create polygon for circle (approximate)
            polygon = ET.SubElement(circle_placemark, 'Polygon')
            outer_ring = ET.SubElement(polygon, 'outerBoundaryIs')
            linear_ring = ET.SubElement(outer_ring, 'LinearRing')
            
            # Generate circle coordinates (approximate circle with 36 points)
            import math
            circle_coords = []
            radius_deg = 1000 / 111320  # Convert 1km to degrees (approximate)
            
            for i in range(37):  # 36 points + closing point
                angle = i * 10 * math.pi / 180  # Every 10 degrees
                lat_offset = radius_deg * math.cos(angle)
                lon_offset = radius_deg * math.sin(angle) / math.cos(math.radians(emitter_lat))
                
                circle_lat = emitter_lat + lat_offset
                circle_lon = emitter_lon + lon_offset
                circle_coords.append(f"{circle_lon},{circle_lat},0")
            
            circle_coordinates = ET.SubElement(linear_ring, 'coordinates')
            circle_coordinates.text = " ".join(circle_coords)
            
            # Style for uncertainty circle
            circle_style = ET.SubElement(circle_placemark, 'Style')
            poly_style = ET.SubElement(circle_style, 'PolyStyle')
            poly_color = ET.SubElement(poly_style, 'color')
            poly_color.text = "4d0000ff"  # Semi-transparent red
            poly_fill = ET.SubElement(poly_style, 'fill')
            poly_fill.text = "1"
            poly_outline = ET.SubElement(poly_style, 'outline')
            poly_outline.text = "1"
            
            line_style = ET.SubElement(circle_style, 'LineStyle')
            line_color = ET.SubElement(line_style, 'color')
            line_color.text = "ff0000ff"  # Red border
            line_width = ET.SubElement(line_style, 'width')
            line_width.text = "2"
        
        # Create folder for aircraft observations (sample)
        aircraft_folder = ET.SubElement(document, 'Folder')
        aircraft_name = ET.SubElement(aircraft_folder, 'name')
        aircraft_name.text = "Aircraft Observations (Sample)"
        
        # Add sample aircraft observation points
        for emitter_id in unique_emitters[:3]:  # Sample from first 3 emitters to avoid clutter
            emitter_data = clustered_df[clustered_df['cluster'] == emitter_id]
            sample_size = min(10, len(emitter_data))
            sample_obs = emitter_data.sample(n=sample_size, random_state=42)
            
            for _, obs in sample_obs.iterrows():
                obs_placemark = ET.SubElement(aircraft_folder, 'Placemark')
                obs_name = ET.SubElement(obs_placemark, 'name')
                obs_name.text = f"Aircraft Obs - E{emitter_id}"
                
                obs_description = ET.SubElement(obs_placemark, 'description')
                obs_description.text = f"""
                Aircraft Observation for Emitter {emitter_id}
                Bearing: {obs['aoa']:.1f}°
                Frequency: {obs['frequency']:.1f} MHz
                Quality: {obs['df_quality']}
                """
                
                # Small aircraft icon style
                obs_style = ET.SubElement(obs_placemark, 'Style')
                obs_icon_style = ET.SubElement(obs_style, 'IconStyle')
                obs_color = ET.SubElement(obs_icon_style, 'color')
                obs_color.text = 'ff00ffff'  # Yellow
                obs_scale = ET.SubElement(obs_icon_style, 'scale')
                obs_scale.text = '0.5'
                
                obs_point = ET.SubElement(obs_placemark, 'Point')
                obs_coordinates = ET.SubElement(obs_point, 'coordinates')
                obs_coordinates.text = f"{obs['Lon']},{obs['Lat']},0"
        
        # Format and save KML
        rough_string = ET.tostring(kml, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        pretty_xml = reparsed.toprettyxml(indent="  ")
        
        # Remove empty lines
        pretty_xml = '\n'.join([line for line in pretty_xml.split('\n') if line.strip()])
        
        # Save to file
        output_path = 'outputs/emitter_locations.kml'
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(pretty_xml)
        
        print(f"✅ KML file saved to: {output_path}")
        print(f"📍 Contains {len(unique_emitters)} emitter locations with detailed information")
        print(f"🌍 Open in Google Earth or any KML-compatible application")
        
        # Print summary
        print(f"\n=== KML FILE CONTENTS ===")
        print(f"• {len(unique_emitters)} Triangulated emitter placemarks")
        print(f"• {len(unique_emitters)} Uncertainty circles (1km radius)")
        print(f"• Sample aircraft observation points")
        print(f"• Detailed popup information for each emitter")
        print(f"• Professional styling and organization")
        
        return output_path
        
    except Exception as e:
        print(f"Error creating KML: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_emitter_kml()