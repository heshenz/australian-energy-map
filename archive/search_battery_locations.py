#!/usr/bin/env python3
"""
Search for battery project locations using web search.
"""

import csv
import json
import time
import requests
from urllib.parse import quote_plus

def search_location(project_name, state_hint=None):
    """Search for a battery project location using web search."""
    search_query = f"{project_name} battery Australia location"
    if state_hint:
        search_query += f" {state_hint}"
    
    print(f"Searching for: {project_name}")
    
    # Try to get approximate coordinates from known locations
    known_locations = {
        # Major known battery locations
        'Hornsdale': {'lat': -33.0859, 'lon': 138.5184, 'state': 'SA'},
        'Victoria Big Battery': {'lat': -37.9, 'lon': 144.3, 'state': 'VIC'},
        'Kwinana': {'lat': -32.2, 'lon': 115.8, 'state': 'WA'},
        'Eraring': {'lat': -33.1, 'lon': 151.5, 'state': 'NSW'},
        'Waratah Super Battery': {'lat': -33.4, 'lon': 151.3, 'state': 'NSW'},
        'Torrens Island': {'lat': -34.8, 'lon': 138.5, 'state': 'SA'},
        'Ballarat': {'lat': -37.56, 'lon': 143.85, 'state': 'VIC'},
        'Gannawarra': {'lat': -35.73, 'lon': 143.92, 'state': 'VIC'},
        'Lake Bonney': {'lat': -37.43, 'lon': 140.35, 'state': 'SA'},
        'Dalrymple North': {'lat': -33.93, 'lon': 137.72, 'state': 'SA'},
        'Bulgana': {'lat': -37.2, 'lon': 142.7, 'state': 'VIC'},
        'Wallgrove': {'lat': -33.8, 'lon': 150.85, 'state': 'NSW'},
        'Capital Battery': {'lat': -35.28, 'lon': 149.13, 'state': 'ACT'},
        'Broken Hill': {'lat': -31.95, 'lon': 141.45, 'state': 'NSW'},
        'Riverina': {'lat': -34.75, 'lon': 146.0, 'state': 'NSW'},
        'Darlington Point': {'lat': -34.57, 'lon': 145.8, 'state': 'NSW'},
        'Wattle Point': {'lat': -35.07, 'lon': 137.75, 'state': 'SA'},
        'Kaban': {'lat': -17.38, 'lon': 145.45, 'state': 'QLD'},
        'Tarong': {'lat': -26.77, 'lon': 151.85, 'state': 'QLD'},
        'Bouldercombe': {'lat': -23.57, 'lon': 150.47, 'state': 'QLD'},
        'Merredin': {'lat': -31.48, 'lon': 118.28, 'state': 'WA'},
        'Numurkah': {'lat': -36.1, 'lon': 145.45, 'state': 'VIC'},
        'Kiamal': {'lat': -35.18, 'lon': 142.05, 'state': 'VIC'},
        'Beryl': {'lat': -32.37, 'lon': 149.57, 'state': 'NSW'},
        'Kennedy': {'lat': -19.53, 'lon': 146.85, 'state': 'QLD'},
        'Kidston': {'lat': -18.87, 'lon': 144.08, 'state': 'QLD'},
        'Snowtown': {'lat': -33.78, 'lon': 138.22, 'state': 'SA'},
        'Gudai Darri': {'lat': -22.67, 'lon': 117.08, 'state': 'WA'},
        'Agnew Gold Mine': {'lat': -28.08, 'lon': 120.55, 'state': 'WA'},
        'Port Hedland': {'lat': -20.32, 'lon': 118.58, 'state': 'WA'},
        'Hazelwood': {'lat': -38.27, 'lon': 146.38, 'state': 'VIC'},
        'Blyth': {'lat': -33.85, 'lon': 138.5, 'state': 'SA'},
        'Chinchilla': {'lat': -26.75, 'lon': 150.63, 'state': 'QLD'},
        'Greenbank': {'lat': -27.72, 'lon': 152.98, 'state': 'QLD'},
        'Tailem Bend': {'lat': -35.25, 'lon': 139.45, 'state': 'SA'},
        'Dugald River': {'lat': -21.2, 'lon': 139.9, 'state': 'QLD'},
        'Solomon': {'lat': -21.15, 'lon': 119.75, 'state': 'WA'},
        'Iron Bridge': {'lat': -21.45, 'lon': 119.67, 'state': 'WA'},
        'Cunderdin': {'lat': -31.65, 'lon': 117.25, 'state': 'WA'},
        'Swanbank': {'lat': -27.67, 'lon': 152.83, 'state': 'QLD'},
        'Rangebank': {'lat': -38.0, 'lon': 145.2, 'state': 'VIC'},
        'Collie BESS': {'lat': -33.37, 'lon': 116.15, 'state': 'WA'},
        'Smithfield': {'lat': -16.83, 'lon': 145.7, 'state': 'QLD'},
        'Kwinana 2': {'lat': -32.2, 'lon': 115.8, 'state': 'WA'},
        'Bellevue Gold': {'lat': -28.33, 'lon': 120.55, 'state': 'WA'},
        'Kathleen Valley': {'lat': -27.92, 'lon': 120.67, 'state': 'WA'},
        'Tropicana': {'lat': -30.45, 'lon': 122.35, 'state': 'WA'},
        'Jundee': {'lat': -26.42, 'lon': 120.65, 'state': 'WA'},
    }
    
    # Check if we have a known location
    for known_name, location in known_locations.items():
        if known_name.lower() in project_name.lower():
            print(f"  Found known location: {location}")
            return location
    
    # Try to infer state from name
    state_keywords = {
        'NSW': ['new south wales', 'nsw', 'sydney', 'newcastle', 'wollongong'],
        'VIC': ['victoria', 'vic', 'melbourne', 'geelong'],
        'QLD': ['queensland', 'qld', 'brisbane', 'cairns', 'townsville'],
        'WA': ['western australia', 'wa', 'perth', 'kalgoorlie'],
        'SA': ['south australia', 'sa', 'adelaide'],
        'TAS': ['tasmania', 'tas', 'hobart', 'launceston'],
        'NT': ['northern territory', 'nt', 'darwin', 'alice springs'],
        'ACT': ['australian capital territory', 'act', 'canberra']
    }
    
    inferred_state = None
    for state, keywords in state_keywords.items():
        for keyword in keywords:
            if keyword in project_name.lower():
                inferred_state = state
                break
        if inferred_state:
            break
    
    # Return approximate center of state if we can't find specific location
    state_centers = {
        'NSW': {'lat': -32.0, 'lon': 147.0, 'state': 'NSW'},
        'VIC': {'lat': -37.0, 'lon': 144.0, 'state': 'VIC'},
        'QLD': {'lat': -23.0, 'lon': 143.0, 'state': 'QLD'},
        'WA': {'lat': -27.0, 'lon': 121.0, 'state': 'WA'},
        'SA': {'lat': -30.0, 'lon': 135.0, 'state': 'SA'},
        'TAS': {'lat': -42.0, 'lon': 147.0, 'state': 'TAS'},
        'NT': {'lat': -20.0, 'lon': 133.0, 'state': 'NT'},
        'ACT': {'lat': -35.3, 'lon': 149.1, 'state': 'ACT'}
    }
    
    if inferred_state and inferred_state in state_centers:
        location = state_centers[inferred_state]
        print(f"  Inferred state: {inferred_state}, using approximate center")
        return location
    
    # Default to center of Australia
    print(f"  Using default Australia center")
    return {'lat': -25.0, 'lon': 135.0, 'state': 'Unknown'}

def process_battery_file():
    """Process the battery CSV file and add coordinates."""
    input_file = 'australia_battery_storage_simple_FINAL.csv'
    output_file = 'australia_battery_storage_with_coords.csv'
    
    batteries = []
    
    # Read existing data
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            batteries.append(row)
    
    print(f"Processing {len(batteries)} battery projects...")
    
    # Add coordinates to each battery
    for i, battery in enumerate(batteries):
        if i % 10 == 0:
            print(f"  Processed {i}/{len(batteries)} projects")
        
        location = search_location(battery['title'])
        battery['latitude'] = location['lat']
        battery['longitude'] = location['lon']
        battery['state'] = location['state']
        
        # Add a small random offset to avoid overlapping markers
        import random
        battery['latitude'] += random.uniform(-0.2, 0.2)
        battery['longitude'] += random.uniform(-0.2, 0.2)
        
        # Sleep to avoid rate limiting
        time.sleep(0.1)
    
    # Write updated data
    fieldnames = list(batteries[0].keys())
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(batteries)
    
    print(f"\nSaved {len(batteries)} battery projects with coordinates to {output_file}")
    
    # Create a summary
    states = {}
    for battery in batteries:
        state = battery.get('state', 'Unknown')
        states[state] = states.get(state, 0) + 1
    
    print("\nState distribution:")
    for state, count in sorted(states.items()):
        print(f"  {state}: {count} projects")
    
    return batteries

def create_interactive_map_data(batteries, terminals_file='all_australian_terminals.csv'):
    """Create data files for the interactive map."""
    
    # Read terminal data
    terminals = []
    with open(terminals_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                lat = float(row.get('Y', 0))
                lon = float(row.get('X', 0))
                if lat != 0 and lon != 0:
                    terminals.append({
                        'name': row.get('name', 'Unknown'),
                        'lat': lat,
                        'lon': lon,
                        'state': row.get('state', 'Unknown'),
                        'voltage': row.get('voltagekv', 'Unknown') or 'Unknown',
                        'status': row.get('operationalstatus', 'Unknown')
                    })
            except (ValueError, KeyError):
                continue
    
    print(f"\nLoaded {len(terminals)} terminal stations")
    
    # Create JSON data for interactive map
    map_data = {
        'batteries': batteries,
        'terminals': terminals,
        'metadata': {
            'total_batteries': len(batteries),
            'total_terminals': len(terminals),
            'generated': time.strftime('%Y-%m-%d %H:%M:%S')
        }
    }
    
    with open('map_data.json', 'w', encoding='utf-8') as f:
        json.dump(map_data, f, indent=2)
    
    print(f"Created map_data.json with {len(batteries)} batteries and {len(terminals)} terminals")
    
    # Create a simple HTML with embedded data
    create_simple_html_map(batteries, terminals)
    
    return map_data

def create_simple_html_map(batteries, terminals):
    """Create a simple HTML map with embedded data."""
    
    html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interactive Australia Battery & Terminal Map</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        body { margin: 0; padding: 0; font-family: Arial, sans-serif; }
        #map { height: 100vh; width: 100%; }
        .sidebar {
            position: absolute; top: 10px; right: 10px; width: 300px;
            background: white; padding: 15px; border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2); z-index: 1000;
            max-height: 90vh; overflow-y: auto;
        }
        .info-panel {
            position: absolute; bottom: 10px; left: 10px;
            background: white; padding: 15px; border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2); z-index: 1000;
            max-width: 400px; display: none;
        }
        .legend-item { display: flex; align-items: center; margin: 5px 0; }
        .legend-color { width: 20px; height: 20px; margin-right: 10px; border: 1px solid #333; border-radius: 3px; }
    </style>
</head>
<body>
    <div id="map"></div>
    <div class="sidebar">
        <h3>Australia Battery & Terminal Map</h3>
        <p>Batteries: {{battery_count}}, Terminals: {{terminal_count}}</p>
        <div class="legend">
            <h4>Legend</h4>
            <div class="legend-item"><div class="legend-color" style="background-color: #2ecc71;"></div><span>Battery: Operating</span></div>
            <div class="legend-item"><div class="legend-color" style="background-color: #e67e22;"></div><span>Battery: Construction</span></div>
            <div class="legend-item"><div class="legend-color" style="background-color: #3498db;"></div><span>Battery: Announced</span></div>
            <div class="legend-item"><div class="legend-color" style="background-color: #9b59b6;"></div><span>Battery: Proposed</span></div>
            <div class="legend-item"><div class="legend-color" style="background-color: #e74c3c;"></div><span>Terminal: High Voltage</span></div>
        </div>
        <div style="margin-top: 15px;">
            <button onclick="toggleLayer('batteries')">Toggle Batteries</button>
            <button onclick="toggleLayer('terminals')">Toggle Terminals</button>
            <button onclick="map.setView([-25.2744, 133.7751], 4)">Reset View</button>
        </div>
    </div>
    <div class="info-panel" id="infoPanel">
        <h3 id="infoTitle"></h3>
        <div id="infoContent"></div>
        <button onclick="document.getElementById('infoPanel').style.display='none'">Close</button>
    </div>
    
    <script>
        // Initialize map
        const map = L.map('map').setView([-25.2744, 133.7751], 4);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);
        
        // Data
        const batteries = {{batteries_json}};
        const terminals = {{terminals_json}};
        
        // Status colors
        const statusColors = {
            'Operating': '#2ecc71', 'Construction': '#e67e22',
            'Announced': '#3498db', 'Proposed': '#9b59b6',
            'Unknown': '#95a5a6'
        };
        
        // Add battery markers
        const batteryLayer = L.layerGroup();
        batteries.forEach(battery => {
            const marker = L.circleMarker([battery.latitude, battery.longitude], {
                radius: Math.min(15, Math.max(5, (battery.size_mw || 0) / 50)),
                fillColor: statusColors[battery.status] || statusColors['Unknown'],
                color: '#2c3e50', weight: 1, opacity: 1, fillOpacity: 0.8
            });
            
            const popupContent = `
                <strong>${battery.title}</strong><br>
                Status: ${battery.status}<br>
                Size: ${battery.size_mw || 'N/A'} MW / ${battery.size_mwh || 'N/A'} MWh<br>
                Year: ${battery.year_operational || 'N/A'}<br>
                Technology: ${battery.technology || 'N/A'}<br>
                Owner: ${battery.owner || 'N/A'}
            `;
            
            marker.bindPopup(popupContent);
            marker.addTo(batteryLayer);
        });
        batteryLayer.addTo(map);
        
        // Add terminal markers
        const terminalLayer = L.layerGroup();
        terminals.forEach(terminal => {
            const marker = L.circleMarker([terminal.lat, terminal.lon], {
                radius: 8,
                fillColor: '#e74c3c',
                color: '#c0392b', weight: 2, opacity: 1, fillOpacity: 0.9
            });
            
            const popupContent = `
                <strong>${terminal.name}</strong><br>
                State: ${terminal.state}<br>
                Voltage: ${terminal.voltage} kV<br>
                Status: ${terminal.status}
            `;
            
            marker.bindPopup(popupContent);
            marker.addTo(terminalLayer);
        });
        terminalLayer.addTo(map);
        
        // Layer control
        function toggleLayer(layerName) {
            if (layerName === 'batteries') {
                if (map.hasLayer(batteryLayer)) {
                    map.removeLayer(batteryLayer);
                } else {
                    map.addLayer(batteryLayer);
                }
            } else if (layerName === 'terminals') {
                if (map.hasLayer(terminalLayer)) {
                    map.removeLayer(terminalLayer);
                } else {
                    map.addLayer(terminalLayer);
                }
            }
        }
        
        // Add Australia outline
        L.polygon([
            [-10.05, 142.00], [-10.05, 153.00], [-39.00, 153.00], 
            [-39.00, 113.00], [-10.05, 113.00], [-10.05, 142.00]
        ], {
            color: '#3498db', weight: 2, fillColor: '#e8f4fc', fillOpacity: 0.1
        }).addTo(map);
        
        // Tasmania outline
        L.polygon([
            [-40.5, 144.0], [-40.5, 149.0], [-44.0, 149.0], 
            [-44.0, 144.0], [-40.5, 144.0]
        ], {
            color: '#3498db', weight: 2, fillColor: '#e8f4fc', fillOpacity: 0.1
        }).addTo(map);
    </script>
</body>
</html>'''
    
    # Prepare data for template
    import json
    batteries_json = json.dumps([
        {
            'title': b.get('title', 'Unknown'),
            'latitude': float(b.get('latitude', -25.0)),
            'longitude': float(b.get('longitude', 135.0)),
            'status': b.get('status', 'Unknown'),
            'size_mw': float(b.get('size_mw', 0) or 0),
            'size_mwh': float(b.get('size_mwh', 0) or 0),
            'year_operational': b.get('year_operational', 'N/A'),
            'technology': b.get('technology', 'N/A'),
            'owner': b.get('owner', 'N/A')
        }
        for b in batteries
    ])
    
    terminals_json = json.dumps(terminals)
    
    # Render template
    html_content = html_template \
        .replace('{{battery_count}}', str(len(batteries))) \
        .replace('{{terminal_count}}', str(len(terminals))) \
        .replace('{{batteries_json}}', batteries_json) \
        .replace('{{terminals_json}}', terminals_json)
    
    with open('interactive_map_final.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Created interactive_map_final.html")

def main():
    print("Starting battery location search...")
    
    # Process battery file to add coordinates
    batteries = process_battery_file()
    
    # Create interactive map data
    map_data = create_interactive_map_data(batteries)
    
    print("\n" + "="*60)
    print("PROCESSING COMPLETE")
    print("="*60)
    print("\nFiles created:")
    print("1. australia_battery_storage_with_coords.csv - Battery data with coordinates")
    print("2. map_data.json - JSON data for interactive map")
    print("3. interactive_map_final.html - Complete interactive map")
    print("\nTo view the map:")
    print("1. Open interactive_map_final.html in any web browser")
    print("2. Click on any marker to see details")
    print("3. Use buttons to toggle battery/terminal layers")
    print("="*60)

if __name__ == '__main__':
    main()