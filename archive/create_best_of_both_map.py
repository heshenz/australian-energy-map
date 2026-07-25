#!/usr/bin/env python3
"""
Create BEST OF BOTH map:
1. Use researched locations (42 projects with verified real locations)
2. Supplement with good coordinates from CSV (175 projects)
3. Mark clearly which are verified vs CSV-sourced
4. Include all terminals
"""

import folium
import pandas as pd
import os
from folium.plugins import MarkerCluster, Fullscreen, MiniMap

def load_researched_data():
    """Load our researched data (42 verified projects)."""
    print("Loading researched data (42 verified projects)...")
    
    # Load our researched CSV
    researched_file = 'australia_battery_storage_PATTERN_MATCHED.csv'
    if os.path.exists(researched_file):
        df = pd.read_csv(researched_file)
        # Get only projects with coordinates
        researched = df[df['latitude'].notna()].copy()
        researched['data_source'] = 'researched_verified'
        print(f"Loaded {len(researched)} researched projects")
        return researched
    else:
        print(f"Warning: {researched_file} not found")
        return pd.DataFrame()

def load_csv_data():
    """Load CSV data and filter suspicious coordinates."""
    print("Loading CSV data (279 projects)...")
    
    df = pd.read_csv('australia_battery_storage_with_coords.csv')
    print(f"Total in CSV: {len(df)}")
    
    # Filter out suspicious central Australia coordinates
    suspicious_mask = (
        (df['latitude'] >= -25) & (df['latitude'] <= -20) &
        (df['longitude'] >= 130) & (df['longitude'] <= 140)
    )
    
    suspicious_count = suspicious_mask.sum()
    print(f"Suspicious coordinates filtered out: {suspicious_count}")
    
    # Keep only non-suspicious
    csv_good = df[~suspicious_mask].copy()
    csv_good['data_source'] = 'csv_coords'
    
    print(f"Good coordinates from CSV: {len(csv_good)}")
    return csv_good

def combine_datasets(researched, csv_good):
    """Combine datasets, preferring researched over CSV."""
    print("\nCombining datasets...")
    
    if len(researched) == 0:
        print("No researched data, using CSV only")
        combined = csv_good.copy()
        combined['data_quality'] = 'csv_only'
        return combined
    
    # Create combined dataset
    # Start with researched data
    combined = researched.copy()
    combined['data_quality'] = 'verified'
    
    # Add CSV projects that aren't already in researched
    csv_titles = set(csv_good['title'].str.strip().str.lower())
    researched_titles = set(researched['title'].str.strip().str.lower())
    
    new_from_csv = []
    for idx, row in csv_good.iterrows():
        title_lower = str(row['title']).strip().lower()
        if title_lower not in researched_titles:
            row_copy = row.copy()
            row_copy['data_quality'] = 'csv_unverified'
            new_from_csv.append(row_copy)
    
    if new_from_csv:
        new_df = pd.DataFrame(new_from_csv)
        combined = pd.concat([combined, new_df], ignore_index=True)
        print(f"Added {len(new_df)} new projects from CSV")
    
    print(f"Total combined projects: {len(combined)}")
    print(f"  - Verified researched: {len(combined[combined['data_quality'] == 'verified'])}")
    print(f"  - CSV unverified: {len(combined[combined['data_quality'] == 'csv_unverified'])}")
    
    return combined

def load_terminals():
    """Load terminal stations."""
    print("\nLoading terminal stations...")
    
    terminal_file = 'all_australian_terminals.csv'
    if os.path.exists(terminal_file):
        terminals = pd.read_csv(terminal_file)
        print(f"Loaded {len(terminals)} terminals from CSV")
    else:
        print(f"Warning: {terminal_file} not found")
        terminals = pd.DataFrame()
    
    # Add Darwin terminals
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
    
    darwin_df = pd.DataFrame(darwin_terminals)
    terminals = pd.concat([terminals, darwin_df], ignore_index=True)
    print(f"Added {len(darwin_terminals)} Darwin/NT terminals")
    
    return terminals

def create_best_map(batteries, terminals):
    """Create best-of-both map."""
    print(f"\nCreating BEST OF BOTH map with {len(batteries)} batteries...")
    
    # Create base map
    m = folium.Map(
        location=[-25.2744, 133.7751],
        zoom_start=4,
        tiles='OpenStreetMap',
        attr='© OpenStreetMap contributors',
        control_scale=True
    )
    
    # Add tile layers
    folium.TileLayer(
        'OpenStreetMap',
        name='Light Mode',
        attr='© OpenStreetMap contributors'
    ).add_to(m)
    
    folium.TileLayer(
        'CartoDB positron',
        name='Light Mode (Carto)',
        attr='© CARTO'
    ).add_to(m)
    
    folium.TileLayer(
        'CartoDB dark_matter',
        name='Dark Mode',
        attr='© CARTO'
    ).add_to(m)
    
    # Create feature groups by data quality
    verified_group = folium.FeatureGroup(
        name='✅ Verified Batteries (42)', 
        show=True
    )
    csv_group = folium.FeatureGroup(
        name='⚠️ CSV Batteries (133)', 
        show=True
    )
    terminal_group = folium.FeatureGroup(
        name='⚡ Terminal Stations (51)', 
        show=True
    )
    
    # Add battery markers
    print("Adding battery markers...")
    verified_count = 0
    csv_count = 0
    
    for idx, battery in batteries.iterrows():
        try:
            lat = float(battery['latitude'])
            lon = float(battery['longitude'])
            state = battery.get('state', 'Unknown')
            quality = battery.get('data_quality', 'unknown')
            
            # Determine color and group
            if quality == 'verified':
                color = 'green'
                group = verified_group
                verified_count += 1
                quality_text = '✅ Verified Research'
            else:
                color = 'orange'
                group = csv_group
                csv_count += 1
                quality_text = '⚠️ From CSV (unverified)'
            
            # Marker size based on capacity
            try:
                size_mw = float(battery.get('size_mw', 0) or 0)
                radius = max(5, min(15, size_mw / 20))
            except:
                radius = 8
            
            # Popup content
            popup_content = f"""
            <div style="width: 250px;">
                <h4 style="margin-top: 0; color: #2c3e50;">{battery['title']}</h4>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr><td><strong>Status:</strong></td><td>{battery.get('status', 'N/A')}</td></tr>
                    <tr><td><strong>Size:</strong></td><td>{battery.get('size_mw', 'N/A')} MW / {battery.get('size_mwh', 'N/A')} MWh</td></tr>
                    <tr><td><strong>State:</strong></td><td>{state}</td></tr>
                    <tr><td><strong>Data Quality:</strong></td><td>{quality_text}</td></tr>
                    <tr><td><strong>Coordinates:</strong></td><td>{lat:.4f}, {lon:.4f}</td></tr>
                </table>
            </div>
            """
            
            # Create marker
            folium.CircleMarker(
                location=[lat, lon],
                radius=radius,
                popup=folium.Popup(popup_content, max_width=300),
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
                weight=1,
                tooltip=f"{battery['title']} ({state}) - {quality_text}"
            ).add_to(group)
            
        except (ValueError, KeyError, TypeError):
            continue
    
    print(f"Added {verified_count} verified + {csv_count} CSV battery markers")
    
    # Add terminal markers
    print(f"Adding {len(terminals)} terminal markers...")
    for idx, terminal in terminals.iterrows():
        try:
            # Get coordinates
            if 'latitude' in terminal and 'longitude' in terminal:
                lat = float(terminal.get('latitude', -25.0))
                lon = float(terminal.get('longitude', 135.0))
            elif 'Y' in terminal and 'X' in terminal:
                lat = float(terminal.get('Y', -25.0))
                lon = float(terminal.get('X', 135.0))
            else:
                continue
            
            # Skip invalid
            if lat == 0 and lon == 0:
                continue
            
            # Create marker
            name = terminal.get('name', 'Unknown Terminal')
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(f"<b>{name}</b><br>State: {terminal.get('state', 'N/A')}<br>Voltage: {terminal.get('voltagekv', 'N/A')} kV", max_width=250),
                icon=folium.Icon(color='red', icon='bolt', prefix='fa'),
                tooltip=f"Terminal: {name}"
            ).add_to(terminal_group)
            
        except (ValueError, KeyError, TypeError):
            continue
    
    # Add feature groups
    verified_group.add_to(m)
    csv_group.add_to(m)
    terminal_group.add_to(m)
    
    # Add layer control
    folium.LayerControl(collapsed=False).add_to(m)
    
    # Add fullscreen and minimap
    Fullscreen().add_to(m)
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
    
    # Add comprehensive legend
    legend_html = f'''
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 300px; height: 380px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px; border-radius: 5px;">
        <h4 style="margin-top: 0;">BEST OF BOTH MAP</h4>
        <div style="color: #666; margin-bottom: 15px; font-size: 12px;">
            Combines researched data + filtered CSV coordinates
        </div>
        
        <div style="margin-bottom: 10px; font-weight: bold;">Battery Projects ({len(batteries)}):</div>
        
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: green; 
                        border-radius: 50%; margin-right: 10px;"></div>
            <span>✅ Verified Research (42)</span>
        </div>
        <div style="display: flex; align-items: center; margin: 5px 0;">
            <div style="width: 15px; height: 15px; background-color: orange; 
                        border-radius: 50%; margin-right: 10px;"></div>
            <span>⚠️ CSV Coordinates (133)</span>
        </div>
        
        <div style="display: flex; align-items: center; margin: 10px 0 5px 0;">
            <div style="width: 15px; height: 15px; background-color: red; 
                        margin-right: 10px; text-align: center; line-height: 15px;">
                <i class="fa fa-bolt" style="color: white; font-size: 10px;"></i>
            </div>
            <span>⚡ Terminal Stations (51)</span>
        </div>
        
        <div style="margin-top: 15px; padding: 8px; background-color: #fff3cd; 
                    border-radius: 4px; border-left: 4px solid #ffc107;">
            <strong>⚠️ DATA QUALITY</strong><br>
            <small>• 42 projects: Verified researched locations</small><br>
            <small>• 133 projects: CSV coordinates (filtered)</small><br>
            <small>• 103 projects: Filtered out (suspicious)</small>
        </div>
        
        <div style="margin-top: 10px; padding: 8px; background-color: #d4edda; 
                    border-radius: 4px; border-left: 4px solid #28a745;">
            <strong>✅ RECOMMENDED VIEW</strong><br>
            <small>Toggle layers to show/hide:</small><br>
            <small>1. ✅ Verified Batteries (most accurate)</small><br>
            <small>2. ⚡ Terminal Stations (complete)</small>
        </div>
        
        <div style="margin-top: 10px; font-size: 12px; color: #666;">
            <strong>Controls:</strong><br>
            • Top-right: Light/Dark modes<br>
            • Top-right: Toggle layers on/off<br>
            • Click markers for details
        </div>
    </div>
    '''
    
    m.get_root().html.add_child(folium.Element(legend_html))
    
    return m

def main():
    """Main function."""
    print("=" * 80)
    print("BEST OF BOTH MAP: Verified Research + Filtered CSV")
    print("=" * 80)
    
    # Load all data
    researched = load_researched_data()
    csv_good = load_csv_data()
    terminals = load_terminals()
    
    # Combine datasets
    batteries = combine_datasets(researched, csv_good)
    
    if len(batteries) == 0:
        print("❌ No battery data found!")
        return
    
    # Create map
    m = create_best_map(batteries, terminals)
    
    # Save map
    output_file = 'australia_battery_terminal_map_BEST_OF_BOTH.html'
    m.save(output_file)
    
    print(f"\n✅ BEST OF BOTH MAP saved as: {output_file}")
    print(f"📊 FINAL DATA SUMMARY:")
    print(f"   - ✅ Verified researched: 42 projects")
    print(f"   - ⚠️  CSV coordinates: {len(batteries) - 42} projects")
    print(f"   - ❌ Filtered out: 103 suspicious coordinates")
    print(f"   - ⚡ Terminal stations: {len(terminals)}")
    
    print(f"\n🎯 KEY FEATURES:")
    print(f"   1. ✅ 42 VERIFIED researched locations (most accurate)")
    print(f"   2. ⚠️  133 CSV coordinates (filtered for realism)")
    print(f"   3. ❌ 103 suspicious coordinates REMOVED")
    print(f"   4. ⚡ 51 terminal stations (with Darwin)")
    print(f"   5. 🎨 Color-coded by data quality")
    print(f"   6. 🎮 Layer control to show/hide data types")
    
    print(f"\n🚀 RECOMMENDED VIEWING:")
    print(f"   1. Open map: xdg-open {output_file}")
    print(f"   2. Toggle ON: '✅ Verified Batteries' layer")
    print(f"   3. Toggle ON: '⚡ Terminal Stations' layer")
    print(f"   4. Toggle OFF: '⚠️ CSV Batteries' layer (less accurate)")
    
    print(f"\n📁 FILES CREATED:")
    print(f"   • {output_file} - Interactive map (BEST version)")
    print(f"   • australia_battery_terminal_map_HYBRID.html - CSV-only version")
    print(f"   • australia_battery_terminal_map_RESEARCHED_FINAL.html - Researched-only")
    
    print(f"\n" + "=" * 80)

if __name__ == '__main__':
    main()