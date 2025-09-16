"""
Sample HTML structure generator to show what the visualization looks like.
This creates a simplified version of the emitter map structure.
"""

def generate_sample_html():
    """
    Generate a sample HTML structure showing the key components of the emitter map.
    """
    html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Emitter Location Visualization</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    
    <!-- Leaflet CSS and JS for interactive mapping -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>
    
    <!-- Font Awesome for icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    
    <style>
        body { margin: 0; padding: 0; }
        #map { height: 100vh; width: 100%; }
        
        .legend {
            position: fixed;
            bottom: 50px;
            left: 50px;
            width: 200px;
            background: white;
            border: 2px solid #ccc;
            border-radius: 5px;
            padding: 10px;
            font-family: Arial, sans-serif;
            font-size: 12px;
            z-index: 1000;
        }
    </style>
</head>

<body>
    <!-- Main map container -->
    <div id="map"></div>
    
    <!-- Legend overlay -->
    <div class="legend">
        <h4>Emitter Map Legend</h4>
        <i class="fa fa-circle" style="color:red"></i> Aircraft Observations<br>
        <i class="fa fa-broadcast-tower"></i> Triangulated Emitters<br>
        <i class="fa fa-circle-o"></i> Uncertainty Areas<br>
        <hr>
        <strong>Total Emitters: 2</strong>
    </div>

    <script>
        // Initialize the map
        var map = L.map('map').setView([-3.0, 20.0], 8);
        
        // Add OpenStreetMap tiles
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);
        
        // Sample emitter locations (triangulated positions)
        var emitter1 = L.marker([-3.763815, 19.958939], {
            icon: L.divIcon({
                className: 'emitter-icon',
                html: '<i class="fa fa-broadcast-tower" style="color: red; font-size: 20px;"></i>',
                iconSize: [20, 20]
            })
        }).addTo(map);
        
        var emitter2 = L.marker([-1.753894, 20.020875], {
            icon: L.divIcon({
                className: 'emitter-icon', 
                html: '<i class="fa fa-broadcast-tower" style="color: blue; font-size: 20px;"></i>',
                iconSize: [20, 20]
            })
        }).addTo(map);
        
        // Add popups with emitter information
        emitter1.bindPopup(`
            <b>Emitter 0</b><br>
            Triangulated Location<br>
            Lat: -3.763815<br>
            Lon: 19.958939<br>
            Observations: 3687<br>
            Freq: 1057.6 ± 23.1 MHz
        `);
        
        emitter2.bindPopup(`
            <b>Emitter 1</b><br>
            Triangulated Location<br>
            Lat: -1.753894<br>
            Lon: 20.020875<br>
            Observations: 7346<br>
            Freq: 3141.2 ± 280.2 MHz
        `);
        
        // Add uncertainty circles around emitters
        L.circle([-3.763815, 19.958939], {
            color: 'red',
            fillColor: 'red',
            fillOpacity: 0.1,
            radius: 1000,  // 1km uncertainty radius
            dashArray: '5, 5'
        }).addTo(map).bindPopup('Emitter 0 uncertainty area');
        
        L.circle([-1.753894, 20.020875], {
            color: 'blue',
            fillColor: 'blue', 
            fillOpacity: 0.1,
            radius: 1000,  // 1km uncertainty radius
            dashArray: '5, 5'
        }).addTo(map).bindPopup('Emitter 1 uncertainty area');
        
        // Sample aircraft observation points (subset for performance)
        var aircraftObs = [
            {lat: -4.4976, lon: 20.0, emitter: 0},
            {lat: -4.2, lon: 20.0, emitter: 0},
            {lat: -3.8, lon: 20.0, emitter: 0},
            {lat: -3.9999, lon: 20.0, emitter: 1},
            {lat: -2.5, lon: 20.0, emitter: 1},
            {lat: -1.2, lon: 20.0, emitter: 1}
        ];
        
        // Plot aircraft observations
        aircraftObs.forEach(function(obs) {
            var color = obs.emitter === 0 ? 'red' : 'blue';
            L.circleMarker([obs.lat, obs.lon], {
                radius: 3,
                fillColor: color,
                color: color,
                weight: 1,
                opacity: 0.8,
                fillOpacity: 0.6
            }).addTo(map).bindPopup(`Aircraft observation for Emitter ${obs.emitter}`);
        });
        
        // Add bearing lines (sample)
        L.polyline([[-4.4976, 20.0], [-3.763815, 19.958939]], {
            color: 'red',
            weight: 1,
            opacity: 0.5,
            dashArray: '2, 4'
        }).addTo(map).bindPopup('Bearing line to Emitter 0');
        
        L.polyline([[-3.9999, 20.0], [-1.753894, 20.020875]], {
            color: 'blue', 
            weight: 1,
            opacity: 0.5,
            dashArray: '2, 4'
        }).addTo(map).bindPopup('Bearing line to Emitter 1');
        
        // Add measurement control
        console.log('Interactive emitter map loaded successfully');
    </script>
</body>
</html>
    """
    
    return html_content

def save_sample_html():
    """
    Save a sample HTML file to show the structure.
    """
    html_content = generate_sample_html()
    
    with open('outputs/sample_map_structure.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print("✅ Sample HTML structure saved to: outputs/sample_map_structure.html")
    print()
    print("This sample shows the basic structure of the interactive map:")
    print("• Interactive Leaflet map with zoom/pan controls")
    print("• Emitter markers with broadcast tower icons")
    print("• Aircraft observation points as small circles")
    print("• Uncertainty circles around emitters")
    print("• Bearing lines connecting observations to emitters")
    print("• Popup information on click")
    print("• Legend overlay with map symbols")
    print()
    print("The actual generated map contains:")
    print(f"• All 11,033 aircraft observations")
    print(f"• 2 triangulated emitter locations")
    print(f"• Full interactive features (measure tool, etc.)")
    print(f"• Complete styling and FontAwesome icons")

if __name__ == "__main__":
    save_sample_html()