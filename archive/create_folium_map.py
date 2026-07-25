#!/usr/bin/env python3
"""
Create an interactive map using Folium with working tile providers.
"""

import folium
import pandas as pd
import json
import os
from folium.plugins import MarkerCluster, Fullscreen, MiniMap

def load_data():
    """Load battery and terminal data."""
    print("Loading data...")
    
    # Load battery data with coordinates
    battery_file = 'australia_battery_storage_with_coords.csv'
    if os.path.exists(battery_file):
        batteries = pd.read_csv(battery_file)
        print(f"Loaded {len(batteries)} battery projects")
    else:
        print(f"Warning: {battery_file} not found, using sample data")
        batteries = pd.DataFrame({
            'title': ['Hornsdale Power Reserve', 'Victoria Big Battery'],
            'latitude': [-33.0859, -37.9],
            'longitude': [138.5184, 144.3],
            'status': ['Operating', 'Operating'],
            'size_mw': [150, 300],
            'size_mwh': [194, 450],
            'year_operational': [2017, 2021],
            'technology': ['Tesla', 'Tesla Megapack'],
            'owner': ['Neoen', 'Neoen']
        })
    
    # Load terminal data
    terminal_file = 'all_australian_terminals.csv'
    if os.path.exists(terminal_file):
        terminals = pd.read_csv(terminal_file)
        print(f"Loaded {len(terminals)} terminal stations")
    else:
        print(f"Warning: {terminal_file} not found")
        terminals = pd.DataFrame()
    
    return batteries, terminals

def create_interactive_map(batteries, terminals):
    """Create an interactive Folium map."""
    print("Creating interactive map...")
    
    # Create base map centered on Australia
    m = folium.Map(
        location=[-25.2744, 133.7751],
        zoom_start=4,
        tiles='CartoDB positron',  # Light theme that works well
        control_scale=True
    )
    
    # Add multiple tile layer options
    folium.TileLayer(
        'OpenStreetMap',
        name='OpenStreetMap',
        attr='© OpenStreetMap contributors'
    ).add_to(m)
    
    folium.TileLayer(
        'CartoDB positron',
        name='Light Map',
        attr='© CARTO'
    ).add_to(m)
    
    folium.TileLayer(
        'CartoDB dark_matter',
        name='Dark Map',
        attr='© CARTO'
    ).add_to(m)
    
    # Add Stamen Terrain tiles (usually reliable)
    folium.TileLayer(
        'Stamen Terrain',
        name='Terrain Map',
        attr='Map tiles by Stamen Design, under CC BY 3.0. Data by OpenStreetMap, under ODbL.'
    ).add_to(m)
    
    # Create feature groups for better control
    battery_group = folium.FeatureGroup(name='Battery Projects', show=True)
    terminal_group = folium.FeatureGroup(name='Terminal Stations', show=True)
    
    # Add battery markers with clustering
    battery_cluster = MarkerCluster(name='Battery Clusters').add_to(battery_group)
    
    # Status colors for batteries
    status_colors = {
        'Operating': 'green',
        'Construction': 'orange',
        'Announced': 'blue',
        'Proposed': 'purple',
        'Unknown': 'gray'
    }
    
    print("Adding battery markers...")
    for idx, battery in batteries.iterrows():
        # Get status color
        status = str(battery.get('status', 'Unknown')).strip()
        color = status_colors.get(status, 'gray')
        
        # Calculate marker size based on capacity
        size_mw = float(battery.get('size_mw', 0) or 0)
        radius = max(5, min(15, size_mw / 20))
        
        # Create popup content
        popup_content = f"""
        <div style="width: 250px;">
            <h4 style="margin-top: 0; color: #2c3e50;">{battery.get('title', 'Unknown')}</h4>
            <table style="width: 100%; border-collapse: collapse;">
                <tr><td><strong>Status:</strong></td><td>{status}</td></tr>
                <tr><td><strong>Size:</strong></td><td>{battery.get('size_mw', 'N/A')} MW / {battery.get('size_mwh', 'N/A')} MWh</td></tr>
                <tr><td><strong>Year:</strong></td><td>{battery.get('year_operational', 'N/A')}</td></tr>
                <tr><td><strong>Technology:</strong></td><td>{battery.get('technology', 'N/A')}</td></tr>
                <tr><td><strong>Owner:</strong></td><td>{battery.get('owner', 'N/A')}</td></tr>
                <tr><td><strong>Coordinates:</strong></td><td>{battery.get('latitude', 'N/A'):.4f}, {battery.get('longitude', 'N/A'):.4f}</td></tr>
            </table>
        </div>
        """
        
        # Create circle marker
        folium.CircleMarker(
            location=[battery.get('latitude', -25.0), battery.get('longitude', 135.0)],
            radius=radius,
            popup=folium.Popup(popup_content, max_width=300),
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            weight=1
        ).add_to(battery_cluster)
    
    # Add terminal markers
    print("Adding terminal markers...")
    for idx, terminal in terminals.iterrows():
        try:
            lat = float(terminal.get('Y', terminal.get('y_coordinate', -25.0)))
            lon = float(terminal.get('X', terminal.get('x_coordinate', 135.0)))
            
            # Skip if coordinates are invalid
            if lat == 0 and lon == 0:
                continue
                
            # Create popup content
            popup_content = f"""
            <div style="width: 250px;">
                <h4 style="margin-top: 0; color: #2c3e50;">{terminal.get('name', 'Unknown Terminal')}</h4>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr><td><strong>State:</strong></td><td>{terminal.get('state', 'N/A')}</td></tr>
                    <tr><td><strong>Voltage:</strong></td><td>{terminal.get('voltagekv', 'N/A')} kV</td></tr>
                    <tr><td><strong>Status:</strong></td><td>{terminal.get('operationalstatus', 'N/A')}</td></tr>
                    <tr><td><strong>Coordinates:</strong></td><td>{lat:.4f}, {lon:.4f}</td></tr>
                </table>
            </div>
            """
            
            # Create marker with different icon for terminals
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(popup_content, max_width=300),
                icon=folium.Icon(
                    color='red',
                    icon='bolt',  # electricity icon
                    prefix='fa'  # font-awesome
                ),
                tooltip=f"Terminal: {terminal.get('name', 'Unknown')}"
            ).add_to(terminal_group)
        except (ValueError, KeyError) as e:
            continue
    
    # Add feature groups to map
    battery_group.add_to(m)
    terminal_group.add_to(m)
    
    # Add layer control
    folium.LayerControl(collapsed=False).add_to(m)
    
    # Add fullscreen button
    Fullscreen().add_to(m)
    
    # Add minimap
    MiniMap().add_to(m)
    
    # Add Australia outline
    australia_coords = [
        [-10.05, 142.00], [-10.05, 153.00], [-39.00, 153.00],
        [-39.00, 113.00], [-10.05, 113.00], [-10.05, 142.00]
    ]
    
    folium.Polygon(
        australia_coords,
        color='blue',
        weight=2,
        fill=True,
        fill_color='blue',
        fill_opacity=0.05,
        popup='Australia'
    ).add_to(m)
    
    # Add Tasmania outline
    tasmania_coords = [
        [-40.5, 144.0], [-40.5, 149.0], [-44.0, 149.0],
        [-44.0, 144.0], [-40.5, 144.0]
    ]
    
    folium.Polygon(
        tasmania_coords,
        color='blue',
        weight=2,
        fill=True,
        fill_color='blue',
        fill_opacity=0.05,
        popup='Tasmania'
    ).add_to(m)
    
    # Add legend
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 180px; height: 220px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px; border-radius: 5px;">
        <h4 style="margin-top: 0;">Legend</h4>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: green; 
                        border-radius: 50%; margin-right: 10px;"></div>
            <span>Battery: Operating</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: orange; 
                        border-radius: 50%; margin-right: 10px;"></div>
            <span>Battery: Construction</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: blue; 
                        border-radius: 50%; margin-right: 10px;"></div>
            <span>Battery: Announced</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: purple; 
                        border-radius: 50%; margin-right: 10px;"></div>
            <span>Battery: Proposed</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: red; 
                        margin-right: 10px; text-align: center; line-height: 15px;">
                <i class="fa fa-bolt" style="color: white; font-size: 10px;"></i>
            </div>
            <span>Terminal Station</span>
        </div>
    </div>
    '''
    
    m.get_root().html.add_child(folium.Element(legend_html))
    
    return m

def main():
    """Main function to create the map."""
    print("=" * 60)
    print("Creating Interactive Australia Battery & Terminal Map")
    print("=" * 60)
    
    # Load data
    batteries, terminals = load_data()
    
    # Create map
    m = create_interactive_map(batteries, terminals)
    
    # Save map
    output_file = 'australia_battery_terminal_map.html'
    m.save(output_file)
    
    print(f"\n✅ Map saved as: {output_file}")
    print(f"📊 Data summary:")
    print(f"   - Battery projects: {len(batteries)}")
    print(f"   - Terminal stations: {len(terminals)}")
    print(f"\n🎯 Features:")
    print(f"   - Multiple tile layers (Light/Dark/Terrain)")
    print(f"   - Clickable markers with detailed info")
    print(f"   - Layer control to toggle batteries/terminals")
    print(f"   - Marker clustering for better performance")
    print(f"   - Fullscreen mode and minimap")
    print(f"   - Australia and Tasmania outlines")
    print(f"   - Interactive legend")
    print(f"\n🚀 To view: Open {output_file} in any web browser")
    print("=" * 60)

if __name__ == '__main__':
    main()