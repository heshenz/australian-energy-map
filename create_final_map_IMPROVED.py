#!/usr/bin/env python3
"""
Create final map after research is complete.
IMPROVED VERSION: Terminal stations use red lightning in triangle icon, larger than battery markers.
"""

import csv
import json
from datetime import datetime

print("="*60)
print("CREATING FINAL MAP (IMPROVED VERSION)")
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
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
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
            font-size: 16px;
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
        .terminal-marker {{
            background: red;
            color: white;
            border-radius: 50%;
            width: 30px;
            height: 30px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 16px;
            font-weight: bold;
            border: 2px solid white;
            box-shadow: 0 0 10px rgba(255,0,0,0.7);
        }}
        .terminal-marker-triangle {{
            background: red;
            color: white;
            width: 0;
            height: 0;
            border-left: 15px solid transparent;
            border-right: 15px solid transparent;
            border-bottom: 26px solid red;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
        }}
        .terminal-marker-triangle i {{
            position: absolute;
            top: 5px;
            color: white;
            font-size: 14px;
        }}
        .cluster-marker {{
            background: rgba(255, 0, 0, 0.8);
            color: white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
            font-weight: bold;
            border: 3px solid white;
            box-shadow: 0 0 15px rgba(255,0,0,0.9);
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
        <p><small><i class="fas fa-bolt" style="color:red;"></i> Terminal stations are highlighted in red</small></p>
    </div>
    
    <div class="stats">
        <h4>Data Coverage</h4>
        <p>Battery projects: {valid_battery}/{len(battery_data)} ({valid_battery/len(battery_data)*100:.1f}%)</p>
        <p>Terminal stations: {len(terminal_processed)}/{len(terminal_data)}</p>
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
            <div style="width: 20px; height: 20px; margin-right: 8px; position: relative;">
                <div style="width: 0; height: 0; border-left: 10px solid transparent; border-right: 10px solid transparent; border-bottom: 17px solid red;"></div>
                <i class="fas fa-bolt" style="position: absolute; top: 2px; left: 5px; color: white; font-size: 10px;"></i>
            </div>
            <span><strong>Terminal Station</strong> (Red Triangle)</span>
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
        
        // Add battery projects (smaller circles)
        batteryData.forEach(project => {{
            const marker = L.circleMarker([project.lat, project.lon], {{
                radius: 5,  // Smaller than before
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
        
        // Create custom terminal icon (red triangle with lightning bolt)
        const TerminalIcon = L.DivIcon.extend({{
            options: {{
                html: `
                    <div class="terminal-marker-triangle">
                        <i class="fas fa-bolt"></i>
                    </div>
                `,
                iconSize: [30, 30],
                iconAnchor: [15, 26],
                popupAnchor: [0, -26],
                className: 'terminal-icon-marker'
            }}
        }});
        
        // Add terminal stations with custom icon
        terminalData.forEach(station => {{
            const icon = new TerminalIcon();
            
            const marker = L.marker([station.lat, station.lon], {{
                icon: icon,
                zIndexOffset: 1000  // Make terminals appear above batteries
            }}).addTo(map);
            
            marker.bindPopup(`
                <div style="max-width: 300px;">
                    <h4><i class="fas fa-bolt" style="color:red;"></i> ${{station.name}}</h4>
                    <p><strong>Type:</strong> Terminal Station</p>
                    <p><strong>State:</strong> ${{station.state}}</p>
                    <p><strong>Voltage:</strong> ${{station.voltage}} kV</p>
                    <p><strong>Status:</strong> ${{station.status}}</p>
                    <p><small>Coordinates: ${{station.lat.toFixed(4)}}, ${{station.lon.toFixed(4)}}</small></p>
                </div>
            `);
            
            // Add hover effect
            marker.on('mouseover', function() {{
                this.openPopup();
            }});
        }});
        
        // Create marker clusters for better visualization
        const batteryCluster = L.markerClusterGroup({{
            iconCreateFunction: function(cluster) {{
                const count = cluster.getChildCount();
                return L.divIcon({{
                    html: `<div class="cluster-marker">${{count}}</div>`,
                    iconSize: [40, 40],
                    className: 'battery-cluster'
                }});
            }},
            maxClusterRadius: 40,
            spiderfyOnMaxZoom: true,
            showCoverageOnHover: false,
            zoomToBoundsOnClick: true
        }});
        
        // Add battery markers to cluster
        batteryData.forEach(project => {{
            const marker = L.circleMarker([project.lat, project.lon], {{
                radius: 5,
                color: project.color,
                fillColor: project.color,
                fillOpacity: 0.7,
                weight: 1
            }});
            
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
            
            batteryCluster.addLayer(marker);
        }});
        
        // Add clusters to map
        map.addLayer(batteryCluster);
        
        // Fit bounds to show all markers
        if (batteryData.length > 0 || terminalData.length > 0) {{
            const bounds = L.latLngBounds(
                batteryData.concat(terminalData).map(item => [item.lat, item.lon])
            );
            map.fitBounds(bounds.pad(0.1));
        }}
        
        // Add layer control
        const overlayMaps = {{
            "Battery Projects (Clustered)": batteryCluster,
            "Terminal Stations": L.layerGroup(terminalData.map(station => {{
                const icon = new TerminalIcon();
                return L.marker([station.lat, station.lon], {{ icon: icon }})
                    .bindPopup(`
                        <div style="max-width: 300px;">
                            <h4><i class="fas fa-bolt" style="color:red;"></i> ${{station.name}}</h4>
                            <p><strong>Type:</strong> Terminal Station</p>
                            <p><strong>State:</strong> ${{station.state}}</p>
                            <p><strong>Voltage:</strong> ${{station.voltage}} kV</p>
                            <p><strong>Status:</strong> ${{station.status}}</p>
                        </div>
                    `);
            }}))
        }};
        
        L.control.layers(null, overlayMaps, {{ collapsed: false }}).addTo(map);
        
        console.log(`Map loaded with ${{batteryData.length}} battery projects and ${{terminalData.length}} terminal stations`);
        
        // Add zoom control
        L.control.zoom({{ position: 'topright' }}).addTo(map);
        
        // Add scale control
        L.control.scale({{ imperial: false, position: 'bottomleft' }}).addTo(map);
    </script>
</body>
</html>'''

# Save HTML
output_file = "FINAL_COMPLETE_MAP_IMPROVED.html"
with open(output_file, "w") as f:
    f.write(html)

print(f"   ✓ Created {output_file}")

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
    },
    "map_features": {
        "battery_marker_size": "5px radius (small circles)",
        "terminal_marker": "red triangle with lightning bolt (30px)",
        "clustering": "enabled for battery projects",
        "layer_control": "enabled",
        "improvements": "Terminal stations are larger and more visible than battery markers"
    }
}

summary_file = "final_map_summary_IMPROVED.json"
with open(summary_file, "w") as f:
    json.dump(summary, f, indent=2)

print(f"   ✓ Created {summary_file}")

print("\n" + "="*60)
print("IMPROVED FINAL MAP CREATED!")
print("="*60)
print(f"""
To view the map:
  xdg-open {output_file}

IMPROVEMENTS:
  • Terminal stations now use RED TRIANGLE with lightning bolt icon
  • Terminal markers are LARGER (30px) than battery markers (5px radius)
  • Terminal markers have Z-INDEX priority (appear above batteries)
  • Battery projects are CLUSTERED for better visualization
  • Layer control added to toggle battery/terminal visibility
  • Hover effects on terminal markers
  • Enhanced legend with visual examples

Summary:
  Battery projects: {valid_battery}/{len(battery_data)} ({valid_battery/len(battery_data)*100:.1f}%)
  Terminal stations: {len(terminal_processed)}/{len(terminal_data)}
  Total markers: {valid_battery + len(terminal_processed)}

Files created:
  - {output_file}
  - {summary_file}

The map shows all projects with valid coordinates.
Projects with placeholder coordinates are excluded.
Terminal stations are now HIGHLY VISIBLE with red triangle markers.
""")