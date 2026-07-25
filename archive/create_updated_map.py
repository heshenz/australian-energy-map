#!/usr/bin/env python3
"""
Create an updated map showing both terminal stations and battery storage projects
with newly researched locations.
"""

import pandas as pd
import folium
from folium import plugins
import os

def load_battery_data():
    """Load battery storage project data"""
    battery_file = "australia_battery_storage_PATTERN_MATCHED.csv"
    df = pd.read_csv(battery_file)
    
    # Filter only projects with coordinates
    df_with_coords = df[df['latitude'].notna() & df['longitude'].notna()].copy()
    
    # Convert to numeric
    df_with_coords['latitude'] = pd.to_numeric(df_with_coords['latitude'], errors='coerce')
    df_with_coords['longitude'] = pd.to_numeric(df_with_coords['longitude'], errors='coerce')
    
    # Drop any rows with NaN coordinates after conversion
    df_with_coords = df_with_coords[df_with_coords['latitude'].notna() & df_with_coords['longitude'].notna()]
    
    print(f"Loaded {len(df_with_coords)} battery projects with coordinates")
    print(f"Total projects in file: {len(df)}")
    print(f"Projects still needing research: {len(df[df['location_source'] == 'needs_research'])}")
    
    return df_with_coords

def load_terminal_data():
    """Load terminal station data"""
    terminal_file = "all_australian_terminals.csv"
    df = pd.read_csv(terminal_file)
    
    # Rename columns for consistency
    df = df.rename(columns={'X': 'longitude', 'Y': 'latitude'})
    
    print(f"Loaded {len(df)} terminal stations")
    
    return df

def create_map(battery_df, terminal_df):
    """Create interactive map with both battery projects and terminal stations"""
    
    # Create base map centered on Australia
    aus_map = folium.Map(location=[-25, 135], zoom_start=4, tiles='CartoDB positron')
    
    # Add battery projects with color coding by status
    status_colors = {
        'Operating': 'green',
        'Construction': 'orange',
        'Announced': 'blue',
        'Proposed': 'purple',
        'Unknown': 'gray'
    }
    
    # Add battery projects
    for idx, row in battery_df.iterrows():
        status = row['status']
        color = status_colors.get(status, 'gray')
        
        # Create popup content
        popup_content = f"""
        <b>{row['title']}</b><br>
        Status: {status}<br>
        Size: {row['size_mw']} MW / {row['size_mwh']} MWh<br>
        Owner: {row['owner']}<br>
        State: {row['state']}<br>
        Source: {row['location_source']}
        """
        
        folium.CircleMarker(
            location=[row['latitude'], row['longitude']],
            radius=6,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=folium.Popup(popup_content, max_width=300)
        ).add_to(aus_map)
    
    # Add terminal stations
    for idx, row in terminal_df.iterrows():
        popup_content = f"""
        <b>{row['name']}</b><br>
        State: {row['state']}<br>
        Voltage: {row['voltagekv']} kV<br>
        Status: {row['operationalstatus']}<br>
        Type: {row['featuretype']} - {row['class']}
        """
        
        folium.Marker(
            location=[row['latitude'], row['longitude']],
            icon=folium.Icon(color='red', icon='bolt', prefix='fa'),
            popup=folium.Popup(popup_content, max_width=300)
        ).add_to(aus_map)
    
    # Add layer control
    folium.LayerControl().add_to(aus_map)
    
    # Add fullscreen button
    plugins.Fullscreen().add_to(aus_map)
    
    # Add legend
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 220px; height: 220px; 
                border:2px solid grey; z-index:9999; font-size:14px;
                background-color:white;
                padding: 10px;
                border-radius: 5px;">
    <b>Map Legend</b><br>
    <i class="fa fa-circle" style="color:green"></i> Battery: Operating<br>
    <i class="fa fa-circle" style="color:orange"></i> Battery: Construction<br>
    <i class="fa fa-circle" style="color:blue"></i> Battery: Announced<br>
    <i class="fa fa-circle" style="color:purple"></i> Battery: Proposed<br>
    <i class="fa fa-bolt" style="color:red"></i> Terminal Station<br>
    <hr>
    <b>Research Progress</b><br>
    Projects with coordinates: ''' + str(len(battery_df)) + '''<br>
    Terminal stations: ''' + str(len(terminal_df)) + '''
    </div>
    '''
    
    aus_map.get_root().html.add_child(folium.Element(legend_html))
    
    return aus_map

def main():
    print("=== Creating Updated Map ===")
    print("Loading data...")
    
    # Load data
    battery_df = load_battery_data()
    terminal_df = load_terminal_data()
    
    print("\nCreating map...")
    aus_map = create_map(battery_df, terminal_df)
    
    # Save map
    output_file = "australia_battery_terminal_map_UPDATED.html"
    aus_map.save(output_file)
    
    print(f"\nMap saved to: {output_file}")
    print(f"Total battery projects displayed: {len(battery_df)}")
    print(f"Total terminal stations displayed: {len(terminal_df)}")
    
    # Create summary
    summary_file = "map_summary.txt"
    with open(summary_file, 'w') as f:
        f.write("=== Map Creation Summary ===\n")
        f.write(f"Date: 2026-04-07\n")
        f.write(f"Battery projects with coordinates: {len(battery_df)}\n")
        f.write(f"Terminal stations: {len(terminal_df)}\n")
        f.write(f"\nBattery projects by status:\n")
        for status in battery_df['status'].unique():
            count = len(battery_df[battery_df['status'] == status])
            f.write(f"  {status}: {count}\n")
        f.write(f"\nBattery projects by state:\n")
        for state in battery_df['state'].unique():
            count = len(battery_df[battery_df['state'] == state])
            f.write(f"  {state}: {count}\n")
    
    print(f"\nSummary saved to: {summary_file}")
    
    # Also create a simple HTML file to view all maps
    view_maps_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Australian Battery Storage Maps</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            h1 { color: #333; }
            .map-container { margin: 20px 0; border: 1px solid #ddd; padding: 10px; }
            iframe { width: 100%; height: 600px; border: none; }
            .info { background: #f5f5f5; padding: 10px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>Australian Battery Storage Project Maps</h1>
        
        <div class="info">
            <h2>Updated Map (2026-04-07)</h2>
            <p>This map shows battery storage projects with newly researched locations and terminal stations.</p>
            <p><strong>Key:</strong></p>
            <ul>
                <li>Green circles: Operating battery projects</li>
                <li>Orange circles: Construction battery projects</li>
                <li>Blue circles: Announced battery projects</li>
                <li>Purple circles: Proposed battery projects</li>
                <li>Red lightning bolts: Terminal stations</li>
            </ul>
        </div>
        
        <div class="map-container">
            <h2>Updated Map with Terminal Stations</h2>
            <iframe src="australia_battery_terminal_map_UPDATED.html"></iframe>
            <p><a href="australia_battery_terminal_map_UPDATED.html" target="_blank">Open in new tab</a></p>
        </div>
        
        <div class="info">
            <h2>Previous Maps</h2>
            <p>For comparison, here are previous versions:</p>
        </div>
        
        <div class="map-container">
            <h2>Final Researched Map</h2>
            <iframe src="australia_battery_terminal_map_REAL_FINAL.html"></iframe>
            <p><a href="australia_battery_terminal_map_REAL_FINAL.html" target="_blank">Open in new tab</a></p>
        </div>
        
        <div class="map-container">
            <h2>Hybrid Map</h2>
            <iframe src="australia_battery_terminal_map_HYBRID.html"></iframe>
            <p><a href="australia_battery_terminal_map_HYBRID.html" target="_blank">Open in new tab</a></p>
        </div>
        
        <div class="map-container">
            <h2>Fixed Map V2</h2>
            <iframe src="australia_battery_terminal_map_FIXED_V2.html"></iframe>
            <p><a href="australia_battery_terminal_map_FIXED_V2.html" target="_blank">Open in new tab</a></p>
        </div>
    </body>
    </html>
    """
    
    with open("view_all_maps_UPDATED.html", "w") as f:
        f.write(view_maps_html)
    
    print(f"\nCreated view_all_maps_UPDATED.html to view all maps")
    print("\n=== Map Creation Complete ===")

if __name__ == "__main__":
    main()