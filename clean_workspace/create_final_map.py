#!/usr/bin/env python3
"""
Create final map after research is complete.
"""

import csv
import json
from datetime import datetime

print("="*60)
print("CREATING FINAL MAP")
print("="*60)

# Read battery data
battery_file = "australia_battery_storage_with_coords.csv"
terminal_file = "all_australian_terminals.csv"

print(f"\n1. Reading {battery_file}...")
battery_data = []
with open(battery_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        battery_data.append(row)

print(f"   Loaded {len(battery_data)} battery projects")

print(f"\n2. Reading {terminal_file}...")
terminal_data = []
with open(terminal_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        terminal_data.append(row)

print(f"   Loaded {len(terminal_data)} terminal stations")

# Process battery data
battery_processed = []
valid_battery = 0
invalid_battery = 0
state_counter = {}

for row in battery_data:
    title = row.get('title', 'Unknown').strip()
    status = row.get('status', 'Unknown').strip()
    state = row.get('state', 'Unknown').strip()
    size_mw = row.get('size_mw', '').strip()
    size_mwh = row.get('size_mwh', '').strip()
    lat = row.get('latitude', '').strip()
    lon = row.get('longitude', '').strip()
    
    # Count states
    state_counter[state] = state_counter.get(state, 0) + 1
    
    if lat and lon:
        try:
            lat_val = float(lat)
            lon_val = float(lon)
            
            # Check if not placeholder
            if not (-26 < lat_val < -24 and 134 < lon_val < 136):
                # Status colors
                status_colors = {
                    'Operating': '#4CAF50',
                    'Construction': '#FF9800',
                    'Announced': '#2196F3',
                    'Proposed': '#9C27B0',
                    'Unknown': '#9E9E9E'
                }
                
                battery_processed.append({
                    'title': title,
                    'status': status,
                    'color': status_colors.get(status, '#9E9E9E'),
                    'size_mw': float(size_mw) if size_mw.replace('.', '', 1).isdigit() else None,
                    'size_mwh': float(size_mwh) if size_mwh.replace('.', '', 1).isdigit() else None,
                    'state': state,
                    'lat': lat_val,
                    'lon': lon_val
                })
                valid_battery += 1
            else:
                invalid_battery += 1
        except:
            invalid_battery += 1
    else:
        invalid_battery += 1

print(f"\n3. Battery data processed:")
print(f"   Valid projects (on map): {valid_battery}")
print(f"   Invalid/missing: {invalid_battery}")
print(f"   Coverage: {valid_battery}/{len(battery_data)} ({valid_battery/len(battery_data)*100:.1f}%)")

print(f"\n   State distribution:")
for state, count in sorted(state_counter.items(), key=lambda x: x[1], reverse=True):
    print(f"     {state}: {count}")

# Process terminal data
terminal_processed = []
for row in terminal_data:
    name = row.get('name', 'Unknown').strip()
    state = row.get('state', 'Unknown').strip()
    voltage = row.get('voltagekv', 'Unknown').strip()
    status = row.get('operationalstatus', 'Unknown').strip()
    x = row.get('X', '').strip()
    y = row.get('Y', '').strip()
    
    if x and y:
        try:
            lon = float(x)
            lat = float(y)
            terminal_processed.append({
                'name': name,
                'state': state,
                'voltage': voltage,
                'status': status,
                'lat': lat,
                'lon': lon
            })
        except:
            pass

print(f"\n4. Terminal data processed:")
print(f"   Valid stations: {len(terminal_processed)}/{len(terminal_data)}")

# Create HTML
print(f"\n5. Creating HTML map...")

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
        .stats {{
            position: absolute;
            top: 10px;
            right: 10px;
            background: white;
            padding: 10px;
            border-radius: 5px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            z-index: 1000;
            max-width: 300px;
        }}
    </style>
</head>
<body>
    <div id="map"></div>
    
    <div id="info">
        <h3>Australian Battery Storage</h3>
        <p><strong>Battery Projects:</strong> {valid_battery}</p>
        <p><strong>Terminal Stations:</strong> {len(terminal_processed)}</p>
        <p><small>Click markers for details</small></p>
    </div>
    
    <div class="stats">
        <h4>Data Coverage</h4>
        <p>Battery projects: {valid_battery}/{len(battery_data)} ({valid_battery/len(battery_data)*100:.1f}%)</p>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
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
        const batteryData = {json.dumps(battery_processed)};
        
        // Terminal data
        const terminalData = {json.dumps(terminal_processed)};
        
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
                    <p><small>Coordinates: ${{project.lat.toFixed(4)}}, ${{project.lon.toFixed(4)}}</small></p>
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
                    <p><strong>Voltage:</strong> ${{station.voltage}}</p>
                    <p><strong>Status:</strong> ${{station.status}}</p>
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

# Save HTML
with open("FINAL_COMPLETE_MAP.html", "w") as f:
    f.write(html)

print(f"   ✓ Created FINAL_COMPLETE_MAP.html")

# Create summary
summary = {
    "generated": datetime.now().isoformat(),
    "battery_projects": {
        "total": len(battery_data),
        "with_valid_coordinates": valid_battery,
        "coverage_percentage": round(valid_battery/len(battery_data)*100, 1),
        "state_distribution": state_counter
    },
    "terminal_stations": {
        "total": len(terminal_data),
        "with_coordinates": len(terminal_processed)
    }
}

with open("final_map_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print(f"   ✓ Created final_map_summary.json")

print("\n" + "="*60)
print("FINAL MAP CREATED!")
print("="*60)
print(f"""
To view the map:
  xdg-open FINAL_COMPLETE_MAP.html

Summary:
  Battery projects: {valid_battery}/{len(battery_data)} ({valid_battery/len(battery_data)*100:.1f}%)
  Terminal stations: {len(terminal_processed)}/{len(terminal_data)}
  Total markers: {valid_battery + len(terminal_processed)}

Files created:
  - FINAL_COMPLETE_MAP.html
  - final_map_summary.json

The map shows all projects with valid coordinates.
Projects with placeholder coordinates are excluded.
""")