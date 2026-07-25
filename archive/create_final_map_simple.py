#!/usr/bin/env python3
"""
Create a final map from the two CSV files.
Simple, direct, no complex systems.
"""

import pandas as pd
import json
from datetime import datetime

print("="*60)
print("CREATING FINAL MAP FROM CSV FILES")
print("="*60)

# Read the CSV files
print("\n1. Reading battery data...")
battery_df = pd.read_csv("australia_battery_storage_with_coords.csv")
print(f"   ✓ Loaded {len(battery_df)} battery projects")

print("\n2. Reading terminal data...")
terminal_df = pd.read_csv("all_australian_terminals.csv")
print(f"   ✓ Loaded {len(terminal_df)} terminal stations")

# Process battery data
battery_data = []
for idx, row in battery_df.iterrows():
    try:
        # Get coordinates
        lat = float(row['latitude']) if pd.notna(row['latitude']) else None
        lon = float(row['longitude']) if pd.notna(row['longitude']) else None
        
        if lat is not None and lon is not None:
            # Get status
            status = str(row['status']) if pd.notna(row['status']) else 'Unknown'
            
            # Status colors
            status_colors = {
                'Operating': '#4CAF50',
                'Construction': '#FF9800',
                'Announced': '#2196F3',
                'Proposed': '#9C27B0',
                'Unknown': '#9E9E9E'
            }
            
            battery_data.append({
                'title': str(row['title']) if pd.notna(row['title']) else 'Unknown',
                'status': status,
                'color': status_colors.get(status, '#9E9E9E'),
                'size_mw': float(row['size_mw']) if pd.notna(row['size_mw']) else None,
                'size_mwh': float(row['size_mwh']) if pd.notna(row['size_mwh']) else None,
                'state': str(row['state']) if pd.notna(row['state']) else 'Unknown',
                'lat': lat,
                'lon': lon
            })
    except Exception as e:
        print(f"   Warning: Skipping battery row {idx}: {e}")

print(f"   ✓ {len(battery_data)} battery projects have valid coordinates")

# Process terminal data
terminal_data = []
for idx, row in terminal_df.iterrows():
    try:
        # Get coordinates (X is longitude, Y is latitude)
        lon = float(row['X']) if pd.notna(row['X']) else None
        lat = float(row['Y']) if pd.notna(row['Y']) else None
        
        if lat is not None and lon is not None:
            terminal_data.append({
                'name': str(row['name']) if pd.notna(row['name']) else 'Unknown',
                'state': str(row['state']) if pd.notna(row['state']) else 'Unknown',
                'voltagekv': str(row['voltagekv']) if pd.notna(row['voltagekv']) else 'Unknown',
                'operationalstatus': str(row['operationalstatus']) if pd.notna(row['operationalstatus']) else 'Unknown',
                'lat': lat,
                'lon': lon
            })
    except Exception as e:
        print(f"   Warning: Skipping terminal row {idx}: {e}")

print(f"   ✓ {len(terminal_data)} terminal stations have valid coordinates")

# Create HTML file
print("\n3. Creating HTML map file...")

html = f'''<!DOCTYPE html>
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
        <p><strong>Battery Projects:</strong> {len(battery_data)}</p>
        <p><strong>Terminal Stations:</strong> {len(terminal_data)}</p>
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
        // Battery data
        const batteryData = {json.dumps(battery_data)};
        
        // Terminal data
        const terminalData = {json.dumps(terminal_data)};
        
        // Initialize map
        const map = L.map('map').setView([-25, 135], 4);
        
        // Add tile layer
        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            attribution: '© OpenStreetMap contributors',
            maxZoom: 18
        }}).addTo(map);
        
        // Add battery projects
        batteryData.forEach(project => {{
            const marker = L.circleMarker([project.lat, project.lon], {{
                radius: 6,
                color: project.color,
                fillColor: project.color,
                fillOpacity: 0.7,
                weight: 1
            }}).addTo(map);
            
            const sizeInfo = project.size_mw ? 
                `<p><strong>Size:</strong> ${{project.size_mw}} MW${{project.size_mwh ? ' / ' + project.size_mwh + ' MWh' : ''}}</p>` : 
                '';
            
            marker.bindPopup(`
                <div style="max-width: 300px;">
                    <h4>${{project.title}}</h4>
                    <p><strong>Status:</strong> ${{project.status}}</p>
                    ${{sizeInfo}}
                    <p><strong>State:</strong> ${{project.state}}</p>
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
                    <h4>${{station.name}}</h4>
                    <p><strong>State:</strong> ${{station.state}}</p>
                    <p><strong>Voltage:</strong> ${{station.voltagekv}}</p>
                    <p><strong>Status:</strong> ${{station.operationalstatus}}</p>
                </div>
            `);
        }});
        
        // Fit bounds to show all markers
        if (batteryData.length > 0 || terminalData.length > 0) {{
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
with open("FINAL_MAP.html", "w") as f:
    f.write(html)

print(f"   ✓ Created FINAL_MAP.html")
print(f"   ✓ All data embedded in HTML")
print(f"   ✓ Ready to open in browser")

# Create a simple summary
print("\n4. Creating summary...")
summary = {
    "generated": datetime.now().isoformat(),
    "battery_projects": {
        "total_in_csv": len(battery_df),
        "with_coordinates": len(battery_data),
        "by_status": battery_df['status'].value_counts().to_dict()
    },
    "terminal_stations": {
        "total_in_csv": len(terminal_df),
        "with_coordinates": len(terminal_data),
        "by_state": terminal_df['state'].value_counts().to_dict()
    }
}

with open("map_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print(f"   ✓ Created map_summary.json")

print("\n" + "="*60)
print("MAP CREATION COMPLETE!")
print("="*60)
print("\nTo view the map:")
print("1. Open 'FINAL_MAP.html' in a web browser")
print("2. All data is embedded - no external files needed")
print("\nSummary:")
print(f"   Battery projects on map: {len(battery_data)}")
print(f"   Terminal stations on map: {len(terminal_data)}")
print(f"   Total markers: {len(battery_data) + len(terminal_data)}")
print("\nFiles created:")
print("   - FINAL_MAP.html (main map file)")
print("   - map_summary.json (summary statistics)")