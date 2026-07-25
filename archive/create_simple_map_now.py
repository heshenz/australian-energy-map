#!/usr/bin/env python3
"""
Create a simple map directly from the two CSV files.
No complex systems, just read CSV and create HTML.
"""

import pandas as pd
import json
from datetime import datetime

print("="*60)
print("CREATING SIMPLE MAP FROM CSV FILES")
print("="*60)

# Step 1: Read the CSV files
print("\n1. Reading battery data...")
battery_df = pd.read_csv("australia_battery_storage_with_coords.csv")
print(f"   ✓ Loaded {len(battery_df)} battery projects")

print("\n2. Reading terminal data...")
terminal_df = pd.read_csv("all_australian_terminals.csv")
# Rename columns if needed
if 'X' in terminal_df.columns and 'Y' in terminal_df.columns:
    terminal_df = terminal_df.rename(columns={'X': 'longitude', 'Y': 'latitude'})
print(f"   ✓ Loaded {len(terminal_df)} terminal stations")

# Step 2: Create simple HTML with embedded data
print("\n3. Creating HTML map with embedded data...")

# Prepare battery data for JavaScript
battery_js_data = []
for idx, row in battery_df.iterrows():
    try:
        lat = float(row['latitude']) if pd.notna(row['latitude']) else None
        lon = float(row['longitude']) if pd.notna(row['longitude']) else None
        
        if lat is not None and lon is not None:
            battery_js_data.append({
                'title': str(row['title']) if pd.notna(row['title']) else 'Unknown',
                'status': str(row['status']) if pd.notna(row['status']) else 'Unknown',
                'size_mw': float(row['size_mw']) if pd.notna(row['size_mw']) else None,
                'size_mwh': float(row['size_mwh']) if pd.notna(row['size_mwh']) else None,
                'state': str(row['state']) if pd.notna(row['state']) else 'Unknown',
                'lat': lat,
                'lon': lon
            })
    except Exception as e:
        print(f"   Warning: Skipping row {idx}: {e}")

print(f"   ✓ {len(battery_js_data)} battery projects have valid coordinates")

# Prepare terminal data for JavaScript
terminal_js_data = []
for idx, row in terminal_df.iterrows():
    try:
        lat = float(row['latitude']) if pd.notna(row['latitude']) else None
        lon = float(row['longitude']) if pd.notna(row['longitude']) else None
        
        if lat is not None and lon is not None:
            terminal_js_data.append({
                'name': str(row['name']) if pd.notna(row['name']) else 'Unknown',
                'state': str(row['state']) if pd.notna(row['state']) else 'Unknown',
                'voltagekv': str(row['voltagekv']) if pd.notna(row['voltagekv']) else 'Unknown',
                'operationalstatus': str(row['operationalstatus']) if pd.notna(row['operationalstatus']) else 'Unknown',
                'lat': lat,
                'lon': lon
            })
    except Exception as e:
        print(f"   Warning: Skipping terminal row {idx}: {e}")

print(f"   ✓ {len(terminal_js_data)} terminal stations have valid coordinates")

# Step 3: Create HTML file with embedded data
html_content = f'''<!DOCTYPE html>
<html>
<head>
    <title>Australian Battery Storage & Terminal Stations</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
        }}
        #map {{
            width: 100%;
            height: 100vh;
        }}
        #info {{
            position: absolute;
            top: 10px;
            left: 10px;
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            z-index: 1000;
            max-width: 300px;
        }}
        .legend {{
            position: absolute;
            bottom: 10px;
            left: 10px;
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            z-index: 1000;
        }}
        .legend-item {{
            margin: 5px 0;
            display: flex;
            align-items: center;
        }}
        .legend-color {{
            width: 15px;
            height: 15px;
            border-radius: 50%;
            margin-right: 8px;
            display: inline-block;
        }}
        .terminal-icon {{
            color: red;
            margin-right: 8px;
        }}
    </style>
</head>
<body>
    <div id="map"></div>
    
    <div id="info">
        <h3>Australian Battery Storage</h3>
        <p><strong>Battery Projects:</strong> {len(battery_js_data)}</p>
        <p><strong>Terminal Stations:</strong> {len(terminal_js_data)}</p>
        <p><small>Click markers for details</small></p>
    </div>
    
    <div class="legend">
        <h4>Legend</h4>
        <div class="legend-item">
            <div class="legend-color" style="background-color: #4CAF50;"></div>
            <span>Operating Battery</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background-color: #FF9800;"></div>
            <span>Construction Battery</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background-color: #2196F3;"></div>
            <span>Announced Battery</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background-color: #9C27B0;"></div>
            <span>Proposed Battery</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background-color: #9E9E9E;"></div>
            <span>Unknown Status</span>
        </div>
        <div class="legend-item">
            <span class="terminal-icon">⚡</span>
            <span>Terminal Station</span>
        </div>
    </div>

    <script>
        // Embedded data
        const batteryData = {json.dumps(battery_js_data)};
        const terminalData = {json.dumps(terminal_js_data)};
        
        // Status colors
        const statusColors = {{
            'Operating': '#4CAF50',
            'Construction': '#FF9800',
            'Announced': '#2196F3',
            'Proposed': '#9C27B0',
            'Unknown': '#9E9E9E'
        }};
        
        // Initialize map
        const map = L.map('map').setView([-25, 135], 4);
        
        // Add tile layer
        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            attribution: '© OpenStreetMap contributors',
            maxZoom: 18
        }}).addTo(map);
        
        // Add battery projects
        batteryData.forEach(project => {{
            const color = statusColors[project.status] || '#9E9E9E';
            
            const marker = L.circleMarker([project.lat, project.lon], {{
                radius: 6,
                color: color,
                fillColor: color,
                fillOpacity: 0.7,
                weight: 1
            }}).addTo(map);
            
            const sizeInfo = project.size_mw ? 
                `<p><strong>Size:</strong> {{{{project.size_mw}}}} MW{{{{project.size_mwh ? ' / ' + project.size_mwh + ' MWh' : ''}}}}</p>` : 
                '';
            
            marker.bindPopup(`
                <div style="max-width: 300px;">
                    <h4>{{{{project.title}}}}</h4>
                    <p><strong>Status:</strong> {{{{project.status}}}}</p>
                    {{{{sizeInfo}}}}
                    <p><strong>State:</strong> {{{{project.state}}}}</p>
                </div>
            `);
        }});
        
        // Add terminal stations
        terminalData.forEach(station => {{
            const icon = L.divIcon({{
                html: '⚡',
                iconSize: [20, 20],
                className: 'terminal-icon'
            }});
            
            const marker = L.marker([station.lat, station.lon], {{
                icon: icon
            }}).addTo(map);
            
            marker.bindPopup(`
                <div style="max-width: 300px;">
                    <h4>{{{{station.name}}}}</h4>
                    <p><strong>State:</strong> {{{{station.state}}}}</p>
                    <p><strong>Voltage:</strong> {{{{station.voltagekv}}}}</p>
                    <p><strong>Status:</strong> {{{{station.operationalstatus}}}}</p>
                </div>
            `);
        }});
        
        // Fit bounds to show all markers
        const allMarkers = [...document.querySelectorAll('.leaflet-marker-icon, .leaflet-interactive')];
        if (allMarkers.length > 0) {{
            const bounds = L.latLngBounds(
                batteryData.concat(terminalData).map(item => [item.lat, item.lon])
            );
            map.fitBounds(bounds.pad(0.1));
        }}
        
        console.log(`Map loaded with ${{batteryData.length}} battery projects and ${{terminalData.length}} terminal stations`);
    </script>
</body>
</html>'''

# Save the HTML file
with open("simple_direct_map.html", "w") as f:
    f.write(html_content)

print(f"\n4. Created simple_direct_map.html")
print(f"   ✓ All data embedded directly in HTML")
print(f"   ✓ No external JSON files needed")
print(f"   ✓ Ready to open in browser")

# Also create a simple JSON version for reference
print("\n5. Creating JSON files for reference...")
json_data = {
    "metadata": {
        "generated": datetime.now().isoformat(),
        "battery_projects": len(battery_js_data),
        "terminal_stations": len(terminal_js_data)
    },
    "battery_projects": battery_js_data,
    "terminal_stations": terminal_js_data
}

with open("map_data_simple.json", "w") as f:
    json.dump(json_data, f, indent=2)

print(f"   ✓ Created map_data_simple.json")

print("\n" + "="*60)
print("MAP CREATION COMPLETE!")
print("="*60)
print("\nTo view the map:")
print("1. Open 'simple_direct_map.html' in a web browser")
print("2. All data is embedded - no external files needed")
print("\nSummary:")
print(f"   Battery projects on map: {len(battery_js_data)}")
print(f"   Terminal stations on map: {len(terminal_js_data)}")
print(f"   Total markers: {len(battery_js_data) + len(terminal_js_data)}")