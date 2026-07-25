#!/usr/bin/env python3
"""
Simple map creator for battery projects and terminal stations
"""

import pandas as pd
import folium
from folium import plugins
import os

print("=== Simple Map Creator ===")
print("Loading battery data...")

# Load battery data
try:
    battery_df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
    # Filter projects with coordinates
    battery_with_coords = battery_df[battery_df['latitude'].notna() & battery_df['longitude'].notna()].copy()
    battery_with_coords['latitude'] = pd.to_numeric(battery_with_coords['latitude'], errors='coerce')
    battery_with_coords['longitude'] = pd.to_numeric(battery_with_coords['longitude'], errors='coerce')
    battery_with_coords = battery_with_coords[battery_with_coords['latitude'].notna() & battery_with_coords['longitude'].notna()]
    print(f"✓ Loaded {len(battery_with_coords)} battery projects with coordinates")
except Exception as e:
    print(f"✗ Error loading battery data: {e}")
    battery_with_coords = pd.DataFrame()

print("Loading terminal data...")
# Load terminal data
try:
    terminal_df = pd.read_csv("all_australian_terminals.csv")
    terminal_df = terminal_df.rename(columns={'X': 'longitude', 'Y': 'latitude'})
    print(f"✓ Loaded {len(terminal_df)} terminal stations")
except Exception as e:
    print(f"✗ Error loading terminal data: {e}")
    terminal_df = pd.DataFrame()

print("Creating map...")
# Create map
aus_map = folium.Map(location=[-25, 135], zoom_start=4, tiles='CartoDB positron')

# Add battery projects
status_colors = {
    'Operating': 'green',
    'Construction': 'orange',
    'Announced': 'blue',
    'Proposed': 'purple',
    'Unknown': 'gray'
}

for idx, row in battery_with_coords.iterrows():
    status = row['status'] if pd.notna(row['status']) else 'Unknown'
    color = status_colors.get(status, 'gray')
    
    popup_content = f"<b>{row['title']}</b><br>Status: {status}<br>Size: {row['size_mw']} MW"
    
    folium.CircleMarker(
        location=[row['latitude'], row['longitude']],
        radius=6,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.7,
        popup=folium.Popup(popup_content, max_width=300)
    ).add_to(aus_map)

# Add terminal stations
for idx, row in terminal_df.iterrows():
    popup_content = f"<b>{row['name']}</b><br>State: {row['state']}<br>Voltage: {row['voltagekv']} kV"
    
    folium.Marker(
        location=[row['latitude'], row['longitude']],
        icon=folium.Icon(color='red', icon='bolt', prefix='fa'),
        popup=folium.Popup(popup_content, max_width=300)
    ).add_to(aus_map)

# Add controls
folium.LayerControl().add_to(aus_map)
plugins.Fullscreen().add_to(aus_map)

# Add legend
legend_html = f'''
<div style="position: fixed; bottom: 50px; left: 50px; width: 220px; height: 200px; 
            border:2px solid grey; z-index:9999; font-size:14px;
            background-color:white; padding: 10px; border-radius: 5px;">
<b>Map Legend</b><br>
<i class="fa fa-circle" style="color:green"></i> Battery: Operating<br>
<i class="fa fa-circle" style="color:orange"></i> Battery: Construction<br>
<i class="fa fa-circle" style="color:blue"></i> Battery: Announced<br>
<i class="fa fa-circle" style="color:purple"></i> Battery: Proposed<br>
<i class="fa fa-bolt" style="color:red"></i> Terminal Station<br>
<hr>
<b>Statistics</b><br>
Battery projects: {len(battery_with_coords)}<br>
Terminal stations: {len(terminal_df)}
</div>
'''

aus_map.get_root().html.add_child(folium.Element(legend_html))

# Save map
output_file = "australia_battery_terminal_map_UPDATED_SIMPLE.html"
aus_map.save(output_file)

print(f"\n✓ Map saved to: {output_file}")
print(f"✓ Battery projects displayed: {len(battery_with_coords)}")
print(f"✓ Terminal stations displayed: {len(terminal_df)}")

# Create summary
summary = f"""=== Map Creation Summary ===
Date: 2026-04-07
Battery projects with coordinates: {len(battery_with_coords)}
Terminal stations: {len(terminal_df)}

Battery Status Breakdown:
"""
for status in ['Operating', 'Construction', 'Announced', 'Proposed', 'Unknown']:
    count = len(battery_with_coords[battery_with_coords['status'] == status]) if 'status' in battery_with_coords.columns else 0
    summary += f"  {status}: {count}\n"

summary += f"\nResearch Progress Note:"
summary += f"\n- Total projects in CSV: {len(battery_df)}"
needs_research = len(battery_df[battery_df['location_source'] == 'needs_research']) if 'location_source' in battery_df.columns else 0
summary += f"\n- Projects still needing research: {needs_research}"
summary += f"\n- Projects researched in latest session: {len(battery_with_coords) - 80} (approx)"

with open("map_summary_simple.txt", "w") as f:
    f.write(summary)

print(f"\n✓ Summary saved to: map_summary_simple.txt")
print("\n=== Map Creation Complete ===")