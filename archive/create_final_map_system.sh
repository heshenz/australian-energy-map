#!/bin/bash

echo "=== Creating Final Map System ==="
echo "Date: $(date)"
echo ""

# Step 1: Update remaining projects
echo "Step 1: Updating remaining projects..."
python3 update_remaining_projects.py

echo ""

# Step 2: Create JSON data files
echo "Step 2: Creating JSON data files..."
python3 create_map_json.py

echo ""

# Step 3: Create summary of what we've done
echo "Step 3: Creating research summary..."

# Count projects by status
echo "=== Research Summary ===" > FINAL_RESEARCH_SUMMARY.md
echo "Date: $(date)" >> FINAL_RESEARCH_SUMMARY.md
echo "" >> FINAL_RESEARCH_SUMMARY.md

# Get statistics from the CSV
python3 -c "
import pandas as pd
df = pd.read_csv('australia_battery_storage_PATTERN_MATCHED.csv')
total = len(df)
with_coords = df['latitude'].notna().sum()
percentage = (with_coords / total) * 100

print(f'Total projects: {total}')
print(f'Projects with coordinates: {with_coords} ({percentage:.1f}%)')
print('')
print('Projects by status:')
status_counts = df['status'].value_counts()
for status, count in status_counts.items():
    print(f'  {status}: {count}')
print('')
print('Projects by state:')
state_counts = df['state'].value_counts()
for state, count in state_counts.items():
    print(f'  {state}: {count}')
" >> FINAL_RESEARCH_SUMMARY.md

echo "" >> FINAL_RESEARCH_SUMMARY.md
echo "=== Files Created ===" >> FINAL_RESEARCH_SUMMARY.md
echo "1. australia_battery_storage_ALL_RESEARCHED.csv - Complete dataset with coordinates" >> FINAL_RESEARCH_SUMMARY.md
echo "2. battery_projects_data.json - JSON data for battery projects" >> FINAL_RESEARCH_SUMMARY.md
echo "3. terminal_stations_data.json - JSON data for terminal stations" >> FINAL_RESEARCH_SUMMARY.md
echo "4. map_data_summary.json - Summary statistics" >> FINAL_RESEARCH_SUMMARY.md
echo "5. json_based_map.html - Interactive map using JSON data" >> FINAL_RESEARCH_SUMMARY.md
echo "6. manual_map.html - Simple manual map" >> FINAL_RESEARCH_SUMMARY.md
echo "7. FINAL_RESEARCH_SUMMARY.md - This summary" >> FINAL_RESEARCH_SUMMARY.md

echo "" >> FINAL_RESEARCH_SUMMARY.md
echo "=== How to Use ===" >> FINAL_RESEARCH_SUMMARY.md
echo "1. Open json_based_map.html in a web browser to view the interactive map" >> FINAL_RESEARCH_SUMMARY.md
echo "2. The map loads data from the JSON files, making it easy to update" >> FINAL_RESEARCH_SUMMARY.md
echo "3. Toggle battery projects and terminal stations using the buttons" >> FINAL_RESEARCH_SUMMARY.md
echo "4. Click on any marker for detailed information" >> FINAL_RESEARCH_SUMMARY.md

echo "✓ Created FINAL_RESEARCH_SUMMARY.md"

echo ""

# Step 4: Create a simple test to verify the JSON files
echo "Step 4: Verifying JSON files..."
python3 -c "
import json
import os

print('Verifying JSON files...')
files = ['battery_projects_data.json', 'terminal_stations_data.json', 'map_data_summary.json']

for file in files:
    if os.path.exists(file):
        try:
            with open(file, 'r') as f:
                data = json.load(f)
            print(f'✓ {file}: Valid JSON, {len(data) if isinstance(data, dict) else \"N/A\"} items')
        except json.JSONDecodeError as e:
            print(f'✗ {file}: Invalid JSON - {e}')
    else:
        print(f'✗ {file}: File not found')
"

echo ""

echo "=== Map System Creation Complete ==="
echo ""
echo "To view the map:"
echo "1. Open 'json_based_map.html' in a web browser"
echo "2. Or open 'manual_map.html' for a simpler version"
echo ""
echo "The JSON-based system makes it easy to:"
echo "- Update data by modifying the JSON files"
echo "- Troubleshoot issues by examining the JSON structure"
echo "- Add new features to the map"
echo "- Export data for other applications"
echo ""
echo "Research progress saved to: FINAL_RESEARCH_SUMMARY.md"