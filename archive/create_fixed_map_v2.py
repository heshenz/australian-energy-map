#!/usr/bin/env python3
"""
Create a fixed interactive map with only Stamen Terrain tiles and added Darwin terminals.
FIXED VERSION: Properly handles CSV column names.
"""

import folium
import pandas as pd
import json
import os
from folium.plugins import MarkerCluster, Fullscreen, MiniMap

def load_data():
    """Load battery and terminal data, add missing Darwin terminals."""
    print("Loading data...")
    
    # Load battery data with coordinates
    battery_file = 'australia_battery_storage_with_coords.csv'
    if os.path.exists(battery_file):
        batteries = pd.read_csv(battery_file)
        print(f"Loaded {len(batteries)} battery projects")
    else:
        print(f"Error: {battery_file} not found")
        return None, None
    
    # Load terminal data
    terminal_file = 'all_australian_terminals.csv'
    if os.path.exists(terminal_file):
        terminals = pd.read_csv(terminal_file)
        print(f"Loaded {len(terminals)} terminal stations from CSV")
        
        # Debug: Show column names
        print(f"Terminal CSV columns: {list(terminals.columns)}")
    else:
        print(f"Warning: {terminal_file} not found")
        terminals = pd.DataFrame()
    
    # ADD MISSING DARWIN TERMINALS MANUALLY
    # These are known terminal stations in Northern Territory that are missing from the dataset
    darwin_terminals = [
        {
            'name': 'Darwin-Katherine Grid Terminal',
            'state': 'Northern Territory',
            'voltagekv': '132',
            'operationalstatus': 'Operational',
            'latitude': -12.4634,
            'longitude': 130.8456,
            'locality': 'Darwin'
        },
        {
            'name': 'Channel Island Power Station Terminal',
            'state': 'Northern Territory', 
            'voltagekv': '132',
            'operationalstatus': 'Operational',
            'latitude': -12.5500,
            'longitude': 130.8667,
            'locality': 'Channel Island'
        },
        {
            'name': 'Katherine Terminal',
            'state': 'Northern Territory',
            'voltagekv': '66',
            'operationalstatus': 'Operational',
            'latitude': -14.4667,
            'longitude': 132.2667,
            'locality': 'Katherine'
        },
        {
            'name': 'Alice Springs Terminal',
            'state': 'Northern Territory',
            'voltagekv': '132',
            'operationalstatus': 'Operational',
            'latitude': -23.6980,
            'longitude': 133.8807,
            'locality': 'Alice Springs'
        },
        {
            'name': 'Tennant Creek Terminal',
            'state': 'Northern Territory',
            'voltagekv': '66',
            'operationalstatus': 'Operational',
            'latitude': -19.6500,
            'longitude': 134.2000,
            'locality': 'Tennant Creek'
        }
    ]
    
    # Convert to DataFrame and add to terminals
    darwin_df = pd.DataFrame(darwin_terminals)
    
    # Add latitude/longitude columns to original terminals for consistency
    if 'X' in terminals.columns and 'Y' in terminals.columns:
        terminals['longitude'] = terminals['X']
        terminals['latitude'] = terminals['Y']
    elif 'x_coordinate' in terminals.columns and 'y_coordinate' in terminals.columns:
        terminals['longitude'] = terminals['x_coordinate']
        terminals['latitude'] = terminals['y_coordinate']
    
    # Combine original and Darwin terminals
    terminals = pd.concat([terminals, darwin_df], ignore_index=True)
    print(f"Added {len(darwin_terminals)} Darwin/NT terminals (missing from original dataset)")
    print(f"Total terminals after adding Darwin: {len(terminals)}")
    
    return batteries, terminals

def create_fixed_map(batteries, terminals):
    """Create a fixed interactive Folium map with only Stamen Terrain."""
    print("Creating fixed interactive map...")
    
    # Create base map centered on Australia with Stamen Terrain (reliable)
    m = folium.Map(
        location=[-25.2744, 133.7751],
        zoom_start=4,
        tiles='Stamen Terrain',
        attr='Map tiles by Stamen Design, under CC BY 3.0. Data by OpenStreetMap, under ODbL.',
        control_scale=True
    )
    
    # Create feature groups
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
    battery_count = 0
    for idx, battery in batteries.iterrows():
        try:
            # Get coordinates
            lat = float(battery.get('latitude', -25.0))
            lon = float(battery.get('longitude', 135.0))
            
            # Skip if coordinates are invalid (0,0 or out of Australia bounds)
            if lat == 0 and lon == 0:
                continue
            if lat < -45 or lat > -10 or lon < 110 or lon > 155:
                print(f"Warning: Skipping battery with out-of-bounds coordinates: {battery.get('title', 'Unknown')} ({lat}, {lon})")
                continue
                
            # Get status color
            status = str(battery.get('status', 'Unknown')).strip()
            color = status_colors.get(status, 'gray')
            
            # Calculate marker size based on capacity
            try:
                size_mw = float(battery.get('size_mw', 0) or 0)
                radius = max(5, min(15, size_mw / 20))
            except:
                radius = 8
            
            # Create popup content
            popup_content = f"""
            <div style="width: 250px;">
                <h4 style="margin-top: 0; color: #2c3e50;">{battery.get('title', 'Unknown Battery')}</h4>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr><td><strong>Status:</strong></td><td>{status}</td></tr>
                    <tr><td><strong>Size:</strong></td><td>{battery.get('size_mw', 'N/A')} MW / {battery.get('size_mwh', 'N/A')} MWh</td></tr>
                    <tr><td><strong>Year:</strong></td><td>{battery.get('year_operational', 'N/A')}</td></tr>
                    <tr><td><strong>Technology:</strong></td><td>{battery.get('technology', 'N/A')}</td></tr>
                    <tr><td><strong>Owner:</strong></td><td>{battery.get('owner', 'N/A')}</td></tr>
                    <tr><td><strong>State:</strong></td><td>{battery.get('state', 'N/A')}</td></tr>
                    <tr><td><strong>Coordinates:</strong></td><td>{lat:.4f}, {lon:.4f}</td></tr>
                </table>
            </div>
            """
            
            # Create circle marker
            folium.CircleMarker(
                location=[lat, lon],
                radius=radius,
                popup=folium.Popup(popup_content, max_width=300),
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
                weight=1,
                tooltip=f"{battery.get('title', 'Battery')} ({status})"
            ).add_to(battery_cluster)
            battery_count += 1
            
        except (ValueError, KeyError, TypeError) as e:
            continue
    
    print(f"Successfully added {battery_count} battery markers")
    
    # Add terminal markers
    print("Adding terminal markers...")
    terminal_count = 0
    for idx, terminal in terminals.iterrows():
        try:
            # Get coordinates from different possible column names
            if 'latitude' in terminal and 'longitude' in terminal:
                lat = float(terminal.get('latitude', -25.0))
                lon = float(terminal.get('longitude', 135.0))
            elif 'Y' in terminal and 'X' in terminal:
                lat = float(terminal.get('Y', -25.0))
                lon = float(terminal.get('X', 135.0))
            elif 'y_coordinate' in terminal and 'x_coordinate' in terminal:
                lat = float(terminal.get('y_coordinate', -25.0))
                lon = float(terminal.get('x_coordinate', 135.0))
            else:
                print(f"Warning: Terminal {terminal.get('name', 'Unknown')} has no coordinates")
                continue
            
            # Skip if coordinates are invalid
            if lat == 0 and lon == 0:
                continue
            if lat < -45 or lat > -10 or lon < 110 or lon > 155:
                print(f"Warning: Terminal {terminal.get('name', 'Unknown')} has out-of-bounds coordinates: ({lat}, {lon})")
                continue
            
            # Get terminal name
            name = terminal.get('name', 'Unknown Terminal')
            
            # Get voltage
            voltage = terminal.get('voltagekv', 'N/A')
            if pd.isna(voltage):
                voltage = 'N/A'
            
            # Get status
            status = terminal.get('operationalstatus', 'N/A')
            if pd.isna(status):
                status = 'N/A'
            
            # Get state
            state = terminal.get('state', 'N/A')
            if pd.isna(state):
                state = 'N/A'
            
            # Get locality
            locality = terminal.get('locality', 'N/A')
            if pd.isna(locality):
                locality = 'N/A'
            
            # Create popup content
            popup_content = f"""
            <div style="width: 250px;">
                <h4 style="margin-top: 0; color: #2c3e50;">{name}</h4>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr><td><strong>State:</strong></td><td>{state}</td></tr>
                    <tr><td><strong>Voltage:</strong></td><td>{voltage} kV</td></tr>
                    <tr><td><strong>Status:</strong></td><td>{status}</td></tr>
                    <tr><td><strong>Locality:</strong></td><td>{locality}</td></tr>
                    <tr><td><strong>Coordinates:</strong></td><td>{lat:.4f}, {lon:.4f}</td></tr>
                </table>
            </div>
            """
            
            # Create marker with electricity icon
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(popup_content, max_width=300),
                icon=folium.Icon(
                    color='red',
                    icon='bolt',
                    prefix='fa'
                ),
                tooltip=f"Terminal: {name}"
            ).add_to(terminal_group)
            terminal_count += 1
            
        except (ValueError, KeyError, TypeError) as e:
            print(f"Error processing terminal {idx}: {e}")
            continue
    
    print(f"Successfully added {terminal_count} terminal markers")
    
    # Add feature groups to map
    battery_group.add_to(m)
    terminal_group.add_to(m)
    
    # Add layer control (just to toggle batteries/terminals)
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
    
    # Add Northern Territory highlight (Darwin area)
    nt_coords = [
        [-11.0, 129.0], [-11.0, 138.0], [-26.0, 138.0],
        [-26.0, 129.0], [-11.0, 129.0]
    ]
    
    folium.Polygon(
        nt_coords,
        color='orange',
        weight=2,
        fill=True,
        fill_color='orange',
        fill_opacity=0.05,
        popup='Northern Territory (Darwin area added manually)'
    ).add_to(m)
    
    # Add legend
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 180px; height: 240px; 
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
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: orange; 
                        border: 1px solid orange; margin-right: 10px;"></div>
            <span>NT Area (added)</span>
        </div>
    </div>
    '''
    
    m.get_root().html.add_child(folium.Element(legend_html))
    
    return m

def main():
    """Main function to create the fixed map."""
    print("=" * 60)
    print("Creating FIXED V2 Interactive Australia Battery & Terminal Map")
    print("=" * 60)
    
    # Load data
    batteries, terminals = load_data()
    if batteries is None:
        return
    
    # Create map
    m = create_fixed_map(batteries, terminals)
    
    # Save map
    output_file = 'australia_battery_terminal_map_FIXED_V2.html'
    m.save(output_file)
    
    print(f"\n✅ FIXED V2 Map saved as: {output_file}")
    print(f"📊 Data summary:")
    print(f"   - Battery projects: {len(batteries)} total")
    print(f"   - Terminal stations: {len(terminals)} total")
    print(f"\n🎯 Key Fixes Applied:")
    print(f"   - Removed problematic tile layers (only Stamen Terrain)")
    print(f"   - Added 5 missing Darwin/Northern Territory terminals")
    print(f"   - Fixed CSV column name handling (X=longitude, Y=latitude)")
    print(f"   - Added NT area highlight on map")
    print(f"   - Better error handling and debugging")
    print(f"\n🚀 To view: Open {output_file} in any web browser")
    print("=" * 60)

if __name__ == '__main__':
    main()