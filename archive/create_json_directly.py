#!/usr/bin/env python3
"""
Create JSON files directly, skipping rows with invalid coordinates.
This is the simplest approach - just ignore bad data.
"""

import pandas as pd
import json
import numpy as np
from datetime import datetime

print("="*60)
print("CREATING JSON FILES (DIRECT APPROACH)")
print("="*60)

def is_valid_coordinate(value):
    """Check if a value is a valid coordinate."""
    if pd.isna(value):
        return False
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False

# Read battery data
print("\n1. Reading battery data...")
battery_df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
print(f"   ✓ Loaded {len(battery_df)} battery projects")

# Filter for valid coordinates
valid_battery_df = battery_df[
    battery_df['latitude'].apply(is_valid_coordinate) & 
    battery_df['longitude'].apply(is_valid_coordinate)
]
print(f"   ✓ {len(valid_battery_df)} projects have valid coordinates")
print(f"   ✗ {len(battery_df) - len(valid_battery_df)} projects skipped (invalid coordinates)")

# Read terminal data
print("\n2. Reading terminal data...")
terminal_df = pd.read_csv("all_australian_terminals.csv")
terminal_df = terminal_df.rename(columns={'X': 'longitude', 'Y': 'latitude'})
print(f"   ✓ Loaded {len(terminal_df)} terminal stations")

# Filter for valid coordinates
valid_terminal_df = terminal_df[
    terminal_df['latitude'].apply(is_valid_coordinate) & 
    terminal_df['longitude'].apply(is_valid_coordinate)
]
print(f"   ✓ {len(valid_terminal_df)} stations have valid coordinates")
print(f"   ✗ {len(terminal_df) - len(valid_terminal_df)} stations skipped (invalid coordinates)")

# Create battery JSON
print("\n3. Creating battery_projects_data.json...")
battery_data = {
    "metadata": {
        "type": "battery_storage_projects",
        "source": "australia_battery_storage_PATTERN_MATCHED.csv",
        "generated": datetime.now().isoformat(),
        "total_projects": len(battery_df),
        "projects_with_valid_coordinates": len(valid_battery_df),
        "projects_skipped": len(battery_df) - len(valid_battery_df)
    },
    "projects": []
}

# Status colors
status_colors = {
    'Operating': '#4CAF50',
    'Construction': '#FF9800',
    'Announced': '#2196F3',
    'Proposed': '#9C27B0',
    'Unknown': '#9E9E9E'
}

for idx, row in valid_battery_df.iterrows():
    status = str(row['status']) if pd.notna(row['status']) else 'Unknown'
    project = {
        "id": int(idx),
        "title": str(row['title']),
        "status": status,
        "color": status_colors.get(status, '#9E9E9E'),
        "size_mw": float(row['size_mw']) if pd.notna(row['size_mw']) else None,
        "size_mwh": float(row['size_mwh']) if pd.notna(row['size_mwh']) else None,
        "state": str(row['state']) if pd.notna(row['state']) else 'Unknown',
        "location_source": str(row['location_source']) if pd.notna(row['location_source']) else 'unknown',
        "latitude": float(row['latitude']),
        "longitude": float(row['longitude'])
    }
    battery_data["projects"].append(project)

with open("battery_projects_data.json", "w") as f:
    json.dump(battery_data, f, indent=2)
print(f"   ✓ Saved {len(battery_data['projects'])} projects to JSON")

# Create terminal JSON
print("\n4. Creating terminal_stations_data.json...")
terminal_data = {
    "metadata": {
        "type": "terminal_stations",
        "source": "all_australian_terminals.csv",
        "generated": datetime.now().isoformat(),
        "total_stations": len(terminal_df),
        "stations_with_valid_coordinates": len(valid_terminal_df),
        "stations_skipped": len(terminal_df) - len(valid_terminal_df)
    },
    "stations": []
}

for idx, row in valid_terminal_df.iterrows():
    station = {
        "id": int(idx),
        "name": str(row['name']) if pd.notna(row['name']) else 'Unknown',
        "state": str(row['state']) if pd.notna(row['state']) else 'Unknown',
        "voltagekv": str(row['voltagekv']) if pd.notna(row['voltagekv']) else 'Unknown',
        "operationalstatus": str(row['operationalstatus']) if pd.notna(row['operationalstatus']) else 'Unknown',
        "latitude": float(row['latitude']),
        "longitude": float(row['longitude'])
    }
    terminal_data["stations"].append(station)

with open("terminal_stations_data.json", "w") as f:
    json.dump(terminal_data, f, indent=2)
print(f"   ✓ Saved {len(terminal_data['stations'])} stations to JSON")

# Create summary
print("\n5. Creating summary...")
summary = {
    "generated": datetime.now().isoformat(),
    "battery_projects": {
        "total": len(battery_df),
        "with_valid_coordinates": len(valid_battery_df),
        "skipped": len(battery_df) - len(valid_battery_df),
        "by_status": battery_df['status'].value_counts().to_dict(),
        "by_state": battery_df['state'].value_counts().to_dict()
    },
    "terminal_stations": {
        "total": len(terminal_df),
        "with_valid_coordinates": len(valid_terminal_df),
        "skipped": len(terminal_df) - len(valid_terminal_df),
        "by_state": terminal_df['state'].value_counts().to_dict()
    }
}

with open("map_data_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print("   ✓ Saved summary to map_data_summary.json")

# Create simple instructions
print("\n6. Creating instructions...")
instructions = f"""=== JSON FILES CREATED SUCCESSFULLY ===
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

FILES CREATED:
1. battery_projects_data.json - {len(battery_data['projects'])} battery projects
2. terminal_stations_data.json - {len(terminal_data['stations'])} terminal stations
3. map_data_summary.json - Summary statistics

DATA SUMMARY:
Battery Projects: {summary['battery_projects']['total']} total
  - With valid coordinates: {summary['battery_projects']['with_valid_coordinates']}
  - Skipped (invalid coordinates): {summary['battery_projects']['skipped']}

Terminal Stations: {summary['terminal_stations']['total']} total
  - With valid coordinates: {summary['terminal_stations']['with_valid_coordinates']}
  - Skipped (invalid coordinates): {summary['terminal_stations']['skipped']}

HOW TO VIEW THE MAP:
1. Open 'simple_json_map.html' in a web browser
2. The map will automatically load data from the JSON files
3. Only projects with valid coordinates will appear on the map

NOTE: Projects with invalid coordinates (like 'QLD' in longitude field) 
have been skipped and won't appear on the map. These need to be fixed 
in the CSV file before they can be displayed.
"""

with open("INSTRUCTIONS.txt", "w") as f:
    f.write(instructions)
print("   ✓ Instructions saved to INSTRUCTIONS.txt")

print("\n" + "="*60)
print("JSON FILES CREATED SUCCESSFULLY!")
print("="*60)
print(f"\nBattery projects on map: {len(battery_data['projects'])}")
print(f"Terminal stations on map: {len(terminal_data['stations'])}")
print(f"\nFiles created:")
print("  - battery_projects_data.json")
print("  - terminal_stations_data.json")
print("  - map_data_summary.json")
print("  - INSTRUCTIONS.txt")
print("\nNow open 'simple_json_map.html' in your web browser!")