#!/usr/bin/env python3
"""
Create a map visualization of Australian terminals.
"""

import csv
import folium
from folium.plugins import MarkerCluster

print("="*60)
print("CREATING AUSTRALIAN TERMINALS MAP")
print("="*60)

# Read the terminals data
terminals = []
with open('Australia_terminals.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        terminals.append(row)

print(f"Loaded {len(terminals)} terminals")

# Create a map centered on Australia
aus_map = folium.Map(location=[-25.2744, 133.7751], zoom_start=4)

# Create a marker cluster for better performance
marker_cluster = MarkerCluster().add_to(aus_map)

# Color coding by state
state_colors = {
    'New South Wales': 'blue',
    'Victoria': 'green',
    'Queensland': 'red',
    'South Australia': 'purple',
    'Western Australia': 'orange',
    'Tasmania': 'darkred',
    'Northern Territory': 'darkblue',
    'Australian Capital Territory': 'pink'
}

# Add markers for each terminal
for term in terminals:
    try:
        lat = float(term['latitude'])
        lon = float(term['longitude'])
        name = term['name']
        state = term['state']
        locality = term['locality']
        source = term['source']
        
        # Get color for this state
        color = state_colors.get(state, 'gray')
        
        # Create popup text
        popup_text = f"""
        <b>{name}</b><br>
        <b>State:</b> {state}<br>
        <b>Locality:</b> {locality}<br>
        <b>Source:</b> {source}<br>
        <b>Coordinates:</b> {lat:.6f}, {lon:.6f}
        """
        
        # Add marker to cluster
        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_text, max_width=300),
            tooltip=name,
            icon=folium.Icon(color=color, icon='bolt', prefix='fa')
        ).add_to(marker_cluster)
        
    except (ValueError, KeyError) as e:
        print(f"  Skipping {term.get('name', 'Unknown')}: {e}")

# Add a legend
legend_html = '''
<div style="position: fixed; 
     bottom: 50px; left: 50px; width: 180px; height: 220px; 
     border:2px solid grey; z-index:9999; font-size:14px;
     background-color:white;
     padding: 10px;">
     <b>Terminals by State</b><br>
'''

for state, color in state_colors.items():
    legend_html += f'''
    <i class="fa fa-circle fa-1x" style="color:{color}"></i> {state}<br>
    '''

legend_html += '</div>'

aus_map.get_root().html.add_child(folium.Element(legend_html))

# Save the map
map_file = 'Australia_terminals_map.html'
aus_map.save(map_file)

print(f"\nCreated map: {map_file}")
print(f"Open in browser to view: xdg-open {map_file}")

# Also create a simple text summary
print("\n" + "="*60)
print("TERMINALS SUMMARY")
print("="*60)

state_counts = {}
for term in terminals:
    state = term['state']
    state_counts[state] = state_counts.get(state, 0) + 1

print("\nTerminals by state:")
for state in sorted(state_counts.keys()):
    print(f"  {state}: {state_counts[state]}")

print(f"\nTotal terminals: {len(terminals)}")
print(f"\nMap saved to: {map_file}")