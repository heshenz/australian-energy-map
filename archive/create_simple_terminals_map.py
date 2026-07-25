#!/usr/bin/env python3
"""
Create a simple HTML map of Australian terminals using Leaflet.
"""

import csv
import json

print("="*60)
print("CREATING SIMPLE AUSTRALIAN TERMINALS MAP")
print("="*60)

# Read the terminals data
terminals = []
with open('Australia_terminals.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        terminals.append(row)

print(f"Loaded {len(terminals)} terminals")

# Create HTML with Leaflet
html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>Australian Terminals Map</title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    
    <!-- Leaflet CSS -->
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
          integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
          crossorigin=""/>
    
    <!-- Leaflet JS -->
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
            integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
            crossorigin=""></script>
    
    <style>
        body {
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
        }
        #map {
            width: 100%;
            height: 100vh;
        }
        .info {
            padding: 6px 8px;
            font: 14px/16px Arial, Helvetica, sans-serif;
            background: white;
            background: rgba(255,255,255,0.8);
            box-shadow: 0 0 15px rgba(0,0,0,0.2);
            border-radius: 5px;
        }
        .info h4 {
            margin: 0 0 5px;
            color: #777;
        }
        .legend {
            line-height: 18px;
            color: #555;
        }
        .legend i {
            width: 18px;
            height: 18px;
            float: left;
            margin-right: 8px;
            opacity: 0.7;
        }
    </style>
</head>
<body>
    <div id="map"></div>
    
    <script>
        // Create map centered on Australia
        var map = L.map('map').setView([-25.2744, 133.7751], 4);
        
        // Add OpenStreetMap tiles
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        }).addTo(map);
        
        // Terminal data
        var terminals = %TERMINALS_DATA%;
        
        // Color coding by state
        var stateColors = {
            'New South Wales': '#1f77b4',
            'Victoria': '#2ca02c',
            'Queensland': '#d62728',
            'South Australia': '#9467bd',
            'Western Australia': '#ff7f0e',
            'Tasmania': '#8c564b',
            'Northern Territory': '#1f77b4',
            'Australian Capital Territory': '#e377c2'
        };
        
        // Add markers
        terminals.forEach(function(terminal) {
            var marker = L.marker([terminal.latitude, terminal.longitude])
                .bindPopup(
                    '<b>' + terminal.name + '</b><br>' +
                    '<b>State:</b> ' + terminal.state + '<br>' +
                    '<b>Locality:</b> ' + terminal.locality + '<br>' +
                    '<b>Source:</b> ' + terminal.source + '<br>' +
                    '<b>Coordinates:</b> ' + terminal.latitude.toFixed(6) + ', ' + terminal.longitude.toFixed(6)
                );
            
            // Add custom icon based on state
            var icon = L.divIcon({
                html: '<div style="background-color: ' + (stateColors[terminal.state] || '#666') + 
                      '; width: 12px; height: 12px; border-radius: 50%; border: 2px solid white;"></div>',
                className: 'custom-marker',
                iconSize: [16, 16]
            });
            
            marker.setIcon(icon);
            marker.addTo(map);
        });
        
        // Add legend
        var legend = L.control({position: 'bottomright'});
        
        legend.onAdd = function (map) {
            var div = L.DomUtil.create('div', 'info legend');
            div.innerHTML = '<h4>Terminals by State</h4>';
            
            for (var state in stateColors) {
                div.innerHTML +=
                    '<i style="background:' + stateColors[state] + '"></i> ' + state + '<br>';
            }
            
            return div;
        };
        
        legend.addTo(map);
        
        // Add info box
        var info = L.control({position: 'topleft'});
        
        info.onAdd = function (map) {
            this._div = L.DomUtil.create('div', 'info');
            this.update();
            return this._div;
        };
        
        info.update = function (props) {
            this._div.innerHTML = '<h4>Australian Terminals</h4>' + 
                'Total: ' + terminals.length + ' terminals<br>' +
                'Click on any marker for details';
        };
        
        info.addTo(map);
    </script>
</body>
</html>
"""

# Prepare terminals data for JavaScript
terminals_js = []
for term in terminals:
    try:
        terminals_js.append({
            'name': term['name'],
            'latitude': float(term['latitude']),
            'longitude': float(term['longitude']),
            'state': term['state'],
            'locality': term['locality'],
            'source': term['source']
        })
    except (ValueError, KeyError):
        continue

# Create the HTML file
html_content = html_template.replace('%TERMINALS_DATA%', json.dumps(terminals_js))

map_file = 'Australia_terminals_map.html'
with open(map_file, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"\nCreated map: {map_file}")
print(f"Open in browser to view: xdg-open {map_file}")

# Create a summary
print("\n" + "="*60)
print("TERMINALS DATASET SUMMARY")
print("="*60)

state_counts = {}
for term in terminals:
    state = term['state']
    state_counts[state] = state_counts.get(state, 0) + 1

print(f"\nTotal terminals: {len(terminals)}")
print("\nDistribution by state:")
for state in sorted(state_counts.keys()):
    print(f"  {state}: {state_counts[state]}")

print(f"\nFiles created:")
print(f"1. Australia_terminals.csv - Main terminals file (111 terminals)")
print(f"2. Australia_terminals_COMPREHENSIVE.csv - Detailed version")
print(f"3. Australia_terminals_SUMMARY.md - Summary document")
print(f"4. Australia_terminals_map.html - Interactive map")
print(f"\nTo view the map: xdg-open Australia_terminals_map.html")