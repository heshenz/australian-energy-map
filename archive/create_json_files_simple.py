#!/usr/bin/env python3
"""
Simple script to create JSON files from CSV data.
This can be run manually by the user.
"""

import pandas as pd
import json
import os
from datetime import datetime

print("=== Creating JSON Files for Battery Storage Map ===")
print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Step 1: Load battery data
print("Step 1: Loading battery data...")
try:
    battery_df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
    print(f"✓ Loaded {len(battery_df)} battery projects")
except Exception as e:
    print(f"✗ Error loading battery data: {e}")
    exit(1)

# Step 2: Load terminal data
print("Step 2: Loading terminal data...")
try:
    terminal_df = pd.read_csv("all_australian_terminals.csv")
    terminal_df = terminal_df.rename(columns={'X': 'longitude', 'Y': 'latitude'})
    print(f"✓ Loaded {len(terminal_df)} terminal stations")
except Exception as e:
    print(f"✗ Error loading terminal data: {e}")
    exit(1)

# Step 3: Create battery JSON
print("Step 3: Creating battery JSON...")
battery_data = {
    "metadata": {
        "type": "battery_storage_projects",
        "source": "australia_battery_storage_PATTERN_MATCHED.csv",
        "generated": datetime.now().isoformat(),
        "total_projects": len(battery_df),
        "projects_with_coordinates": int(battery_df['latitude'].notna().sum()),
        "projects_needing_research": int((battery_df['location_source'] == 'needs_research').sum())
    },
    "projects": []
}

# Status color mapping
status_colors = {
    'Operating': '#4CAF50',
    'Construction': '#FF9800',
    'Announced': '#2196F3',
    'Proposed': '#9C27B0',
    'Unknown': '#9E9E9E'
}

for idx, row in battery_df.iterrows():
    project = {
        "id": idx,
        "title": str(row['title']),
        "status": str(row['status']) if pd.notna(row['status']) else 'Unknown',
        "color": status_colors.get(str(row['status']), '#9E9E9E'),
        "size_mw": float(row['size_mw']) if pd.notna(row['size_mw']) else None,
        "size_mwh": float(row['size_mwh']) if pd.notna(row['size_mwh']) else None,
        "state": str(row['state']) if pd.notna(row['state']) else 'Unknown',
        "location_source": str(row['location_source']) if pd.notna(row['location_source']) else 'unknown',
        "has_coordinates": pd.notna(row['latitude']) and pd.notna(row['longitude'])
    }
    
    if project["has_coordinates"]:
        project["latitude"] = float(row['latitude'])
        project["longitude"] = float(row['longitude'])
    else:
        project["latitude"] = None
        project["longitude"] = None
        
    battery_data["projects"].append(project)

# Save battery JSON
with open("battery_projects_data.json", "w") as f:
    json.dump(battery_data, f, indent=2)
print(f"✓ Saved battery data to: battery_projects_data.json")
print(f"  - Total projects: {len(battery_data['projects'])}")
print(f"  - With coordinates: {sum(1 for p in battery_data['projects'] if p['has_coordinates'])}")

# Step 4: Create terminal JSON
print("\nStep 4: Creating terminal JSON...")
terminal_data = {
    "metadata": {
        "type": "terminal_stations",
        "source": "all_australian_terminals.csv",
        "generated": datetime.now().isoformat(),
        "total_stations": len(terminal_df)
    },
    "stations": []
}

for idx, row in terminal_df.iterrows():
    station = {
        "id": idx,
        "name": str(row['name']) if pd.notna(row['name']) else 'Unknown',
        "state": str(row['state']) if pd.notna(row['state']) else 'Unknown',
        "voltagekv": str(row['voltagekv']) if pd.notna(row['voltagekv']) else 'Unknown',
        "operationalstatus": str(row['operationalstatus']) if pd.notna(row['operationalstatus']) else 'Unknown',
        "latitude": float(row['latitude']) if pd.notna(row['latitude']) else None,
        "longitude": float(row['longitude']) if pd.notna(row['longitude']) else None,
        "has_coordinates": pd.notna(row['latitude']) and pd.notna(row['longitude'])
    }
    
    terminal_data["stations"].append(station)

# Save terminal JSON
with open("terminal_stations_data.json", "w") as f:
    json.dump(terminal_data, f, indent=2)
print(f"✓ Saved terminal data to: terminal_stations_data.json")
print(f"  - Total stations: {len(terminal_data['stations'])}")
print(f"  - With coordinates: {sum(1 for s in terminal_data['stations'] if s['has_coordinates'])}")

# Step 5: Create summary
print("\nStep 5: Creating summary...")
summary = {
    "generated": datetime.now().isoformat(),
    "battery_projects": {
        "total": len(battery_df),
        "with_coordinates": int(battery_df['latitude'].notna().sum()),
        "needs_research": int((battery_df['location_source'] == 'needs_research').sum()),
        "by_status": battery_df['status'].value_counts().to_dict(),
        "by_state": battery_df['state'].value_counts().to_dict()
    },
    "terminal_stations": {
        "total": len(terminal_df),
        "with_coordinates": int(terminal_df['latitude'].notna().sum()),
        "by_state": terminal_df['state'].value_counts().to_dict()
    }
}

with open("map_data_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(f"✓ Saved summary to: map_data_summary.json")

# Step 6: Create simple text summary
print("\nStep 6: Creating text summary...")
text_summary = f"""=== Australian Battery Storage Map Data ===
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

BATTERY PROJECTS:
Total: {summary['battery_projects']['total']}
With coordinates: {summary['battery_projects']['with_coordinates']}
Needing research: {summary['battery_projects']['needs_research']}

TERMINAL STATIONS:
Total: {summary['terminal_stations']['total']}
With coordinates: {summary['terminal_stations']['with_coordinates']}

JSON FILES CREATED:
1. battery_projects_data.json - Battery project data
2. terminal_stations_data.json - Terminal station data
3. map_data_summary.json - Summary statistics

HOW TO USE:
1. Open json_based_map.html in a web browser
2. The map will load data from these JSON files
3. Toggle layers using buttons in the control panel
4. Click markers for detailed information
"""

with open("DATA_SUMMARY.txt", "w") as f:
    f.write(text_summary)
print(f"✓ Saved text summary to: DATA_SUMMARY.txt")

print("\n" + "="*60)
print("JSON FILES CREATION COMPLETE")
print("="*60)
print("\nNext steps:")
print("1. Open 'json_based_map.html' in a web browser")
print("2. The map will load data from the JSON files")
print("3. If you want to update data, edit the CSV files and run this script again")
print("\nFiles created:")
print("  - battery_projects_data.json")
print("  - terminal_stations_data.json")
print("  - map_data_summary.json")
print("  - DATA_SUMMARY.txt")