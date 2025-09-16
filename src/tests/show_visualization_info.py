"""
Script to show information about the visualization files and how to view them.
"""
import os
import webbrowser
from pathlib import Path

def show_visualization_info():
    """
    Display information about the generated visualization files.
    """
    output_dir = Path("outputs")
    
    print("=== VISUALIZATION FILES GENERATED ===")
    print()
    
    # Check for HTML map file
    html_file = output_dir / "emitter_map.html"
    if html_file.exists():
        file_size = html_file.stat().st_size / 1024  # Size in KB
        print(f"📍 INTERACTIVE MAP: {html_file}")
        print(f"   File size: {file_size:.1f} KB")
        print(f"   Full path: {html_file.absolute()}")
        print(f"   Contains: Interactive map with emitter locations, aircraft paths, and uncertainty areas")
        print()
        
        # Show map features
        print("   MAP FEATURES:")
        print("   • Red/Blue circles: Aircraft observation points")
        print("   • Broadcast tower icons: Triangulated emitter locations") 
        print("   • Dashed circles: Uncertainty areas around emitters")
        print("   • Thin lines: Bearing lines from aircraft to emitters")
        print("   • Legend: Shows map symbols and emitter count")
        print("   • Measure tool: Click to measure distances")
        print()
        
        # Instructions to open
        print("   HOW TO VIEW:")
        print("   1. Double-click the HTML file to open in your default browser")
        print("   2. Or copy the file path to your browser address bar")
        print("   3. Or use Python to open it programmatically (see below)")
        print()
    
    # Check for CSV data file
    csv_file = output_dir / "train_clustered.csv"
    if csv_file.exists():
        file_size = csv_file.stat().st_size / 1024  # Size in KB
        print(f"📊 DATA FILE: {csv_file}")
        print(f"   File size: {file_size:.1f} KB")
        print(f"   Contains: All processed data with cluster assignments and emitter locations")
        print()
        
        # Show key columns
        print("   KEY COLUMNS:")
        print("   • Lat, Lon: Aircraft observation positions")
        print("   • emitter_lat, emitter_lon: Triangulated emitter positions")
        print("   • cluster: Emitter ID (0, 1, 2, etc.)")
        print("   • frequency, PRI, pulse_width: Signal characteristics")
        print("   • aoa: Bearing angle from aircraft to emitter")
        print("   • df_quality: Signal quality measure")
        print()
    
    # Show how to open files programmatically
    print("=== PROGRAMMATIC ACCESS ===")
    print()
    print("# Open HTML map in browser:")
    print("import webbrowser")
    print(f"webbrowser.open('{html_file.absolute()}')")
    print()
    
    print("# Load CSV data for analysis:")
    print("import pandas as pd")
    print(f"df = pd.read_csv('{csv_file}')")
    print("print(df[['cluster', 'emitter_lat', 'emitter_lon']].drop_duplicates())")
    print()
    
    # Show visualization structure
    print("=== HTML MAP STRUCTURE ===")
    print()
    print("The interactive map includes:")
    print("1. BASE MAP: OpenStreetMap tiles for geographic context")
    print("2. AIRCRAFT PATHS: Small colored circles showing observation points")
    print("3. EMITTER LOCATIONS: Large broadcast tower icons at triangulated positions") 
    print("4. UNCERTAINTY AREAS: Dashed circles around emitters (1km radius)")
    print("5. BEARING LINES: Lines connecting aircraft observations to emitters")
    print("6. LEGEND: Information panel with symbols and emitter count")
    print("7. CONTROLS: Zoom, pan, and measurement tools")
    print()
    
    # Suggest viewing method
    print("=== RECOMMENDED VIEWING ===")
    print()
    print("For best experience:")
    print("1. Open the HTML file in a modern web browser (Chrome, Firefox, Edge)")
    print("2. Use mouse wheel to zoom in/out")
    print("3. Click and drag to pan around the map")
    print("4. Click on markers to see detailed information")
    print("5. Use the measurement tool to check distances between emitters")
    print()
    
    return html_file

def open_map_in_browser():
    """
    Open the emitter map in the default web browser.
    """
    html_file = Path("outputs/emitter_map.html")
    if html_file.exists():
        try:
            webbrowser.open(f"file://{html_file.absolute()}")
            print(f"✅ Opened {html_file} in your default browser")
        except Exception as e:
            print(f"❌ Error opening browser: {e}")
            print(f"Please manually open: {html_file.absolute()}")
    else:
        print("❌ Map file not found. Please run the pipeline first.")

if __name__ == "__main__":
    show_visualization_info()
    
    # Ask if user wants to open the map
    response = input("\nWould you like to open the interactive map in your browser? (y/n): ")
    if response.lower().startswith('y'):
        open_map_in_browser()