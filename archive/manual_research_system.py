#!/usr/bin/env python3
"""
Manual research system - helps you fill in coordinates based on suburb/town.
"""

import csv
import json
from datetime import datetime

print("="*60)
print("MANUAL RESEARCH SYSTEM")
print("="*60)
print("Helps you fill in coordinates based on actual suburb/town locations")
print("="*60)

# Read the CSV file
input_file = "australia_battery_storage_with_coords.csv"
output_file = "australia_battery_storage_MANUALLY_RESEARCHED.csv"
research_file = "manual_research_guide.md"

# Read all data
data = []
with open(input_file, 'r') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for row in reader:
        data.append(row)

print(f"Loaded {len(data)} projects")

# Identify projects with suspicious coordinates
projects_to_research = []
for i, row in enumerate(data):
    title = row.get('title', '').strip()
    state = row.get('state', 'Unknown').strip()
    lat = row.get('latitude', '').strip()
    lon = row.get('longitude', '').strip()
    
    if lat and lon:
        try:
            lat_val = float(lat)
            lon_val = float(lon)
            # Check if in suspicious area (middle of Australia placeholder)
            if (-26 < lat_val < -24) and (134 < lon_val < 136):
                projects_to_research.append({
                    'index': i,
                    'title': title,
                    'state': state,
                    'current_lat': lat_val,
                    'current_lon': lon_val,
                    'reason': 'Placeholder coordinates'
                })
        except:
            projects_to_research.append({
                'index': i,
                'title': title,
                'state': state,
                'current_lat': lat,
                'current_lon': lon,
                'reason': 'Invalid coordinates'
            })
    else:
        projects_to_research.append({
            'index': i,
            'title': title,
            'state': state,
            'current_lat': lat,
            'current_lon': lon,
            'reason': 'Missing coordinates'
        })

print(f"\nFound {len(projects_to_research)} projects needing manual research")
print(f"That's {len(projects_to_research)/len(data)*100:.1f}% of all projects")

# Create a research guide
research_guide = f"""# MANUAL RESEARCH GUIDE
## Australian Battery Storage Projects

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Total projects: {len(data)}
Projects needing research: {len(projects_to_research)}

## HOW TO RESEARCH:
1. For each project below, search: "[Project Name] battery location Australia"
2. Look for the suburb/town where it's located
3. Find coordinates for that suburb/town
4. Update the CSV file with the correct coordinates

## COORDINATE SOURCES:
- Google Maps: Right-click on location → "What's here?" → Get coordinates
- OpenStreetMap: Search location → Right-click → "Show address" → Get coordinates
- Wikipedia: Often has coordinates in the infobox

## PROJECTS TO RESEARCH:
"""

# Group projects by likely location clues
projects_by_clue = {}

for project in projects_to_research:
    title = project['title']
    
    # Look for location clues in the title
    location_clue = "Unknown"
    
    # Common Australian place names to look for
    australian_places = [
        'Adelaide', 'Melbourne', 'Sydney', 'Brisbane', 'Perth', 'Hobart', 'Darwin', 'Canberra',
        'Newcastle', 'Wollongong', 'Geelong', 'Gold Coast', 'Sunshine Coast', 'Cairns',
        'Townsville', 'Alice Springs', 'Broken Hill', 'Mildura', 'Wagga Wagga', 'Albury'
    ]
    
    for place in australian_places:
        if place.lower() in title.lower():
            location_clue = place
            break
    
    # Look for state abbreviations
    states = ['NSW', 'VIC', 'QLD', 'WA', 'SA', 'TAS', 'NT', 'ACT']
    for state_abbr in states:
        if f" {state_abbr} " in f" {title} ":
            location_clue = state_abbr
            break
    
    if location_clue not in projects_by_clue:
        projects_by_clue[location_clue] = []
    
    projects_by_clue[location_clue].append(project)

# Add to research guide
for location, projects in sorted(projects_by_clue.items()):
    research_guide += f"\n## {location.upper()} ({len(projects)} projects)\n"
    
    for project in projects:
        title = project['title']
        state = project['state']
        reason = project['reason']
        
        research_guide += f"\n### {title}\n"
        research_guide += f"- Current state: {state}\n"
        research_guide += f"- Issue: {reason}\n"
        research_guide += f"- Search query: \"{title} battery location Australia\"\n"
        research_guide += f"- Likely location clue: {location}\n"
        research_guide += f"- Notes: \n"

# Add research tips
research_guide += """

## RESEARCH TIPS:

### 1. Common Battery Project Locations:
- Near existing power stations
- Near renewable energy farms (solar/wind)
- Near transmission lines/substations
- Industrial areas
- Mining sites (for mining operations)

### 2. How to Find Coordinates:
```
Google Maps:
1. Search for "[Project Name] battery"
2. Or search for the suburb/town
3. Right-click on the location
4. Select "What's here?"
5. Get coordinates from the popup

OpenStreetMap:
1. Go to https://www.openstreetmap.org
2. Search for location
3. Right-click → "Show address"
4. Get coordinates from URL or popup
```

### 3. Common Australian Coordinates:
- Adelaide, SA: -34.9285, 138.6007
- Melbourne, VIC: -37.8136, 144.9631
- Sydney, NSW: -33.8688, 151.2093
- Brisbane, QLD: -27.4698, 153.0251
- Perth, WA: -31.9505, 115.8605
- Hobart, TAS: -42.8821, 147.3272
- Darwin, NT: -12.4634, 130.8456
- Canberra, ACT: -35.2809, 149.1300

### 4. Batch Research Method:
1. Pick 10 projects with the same state/location clue
2. Research all 10 at once
3. Update the CSV file
4. Move to next batch

## CSV FILE FORMAT:
The CSV file has these columns:
- title: Project name
- status: Operating/Construction/Announced/Proposed
- size_mw: Size in MW
- size_mwh: Size in MWh
- latitude: Decimal latitude (e.g., -33.8688)
- longitude: Decimal longitude (e.g., 151.2093)
- state: State abbreviation (NSW, VIC, QLD, WA, SA, TAS, NT, ACT)

## UPDATING THE DATA:
1. Open `australia_battery_storage_with_coords.csv` in a spreadsheet editor
2. Find the project row
3. Update latitude and longitude columns
4. Update state column if you can determine it
5. Save the file

## VERIFICATION:
After updating coordinates:
1. Run: `python3 create_final_map.py`
2. Open: `FINAL_COMPLETE_MAP.html`
3. Check if projects appear in correct locations

## START WITH THESE EASY ONES:
Look for projects with clear location names:
- "Darwin" → Northern Territory
- "Kwinana" → Western Australia (near Perth)
- "Ballarat" → Victoria
- "Broken Hill" → New South Wales
- "Mount Piper" → New South Wales

Good luck with the research!
"""

# Save research guide
with open(research_file, 'w') as f:
    f.write(research_guide)

print(f"✓ Created research guide: {research_file}")

# Create a simple CSV with just the projects needing research
research_list = []
for project in projects_to_research:
    idx = project['index']
    original_row = data[idx]
    
    research_list.append({
        'index': idx,
        'title': project['title'],
        'current_state': project['state'],
        'current_latitude': project['current_lat'],
        'current_longitude': project['current_lon'],
        'issue': project['reason'],
        'suggested_search': f"{project['title']} battery location Australia",
        'new_latitude': '',
        'new_longitude': '',
        'new_state': '',
        'notes': ''
    })

# Save research list CSV
research_csv = "projects_needing_research.csv"
with open(research_csv, 'w', newline='') as f:
    fieldnames = ['index', 'title', 'current_state', 'current_latitude', 'current_longitude', 
                  'issue', 'suggested_search', 'new_latitude', 'new_longitude', 'new_state', 'notes']
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(research_list)

print(f"✓ Created research list: {research_csv}")

# Create a batch update script
update_script = '''#!/usr/bin/env python3
"""
Update CSV with manually researched coordinates.
"""

import csv
import sys

def update_coordinates():
    # Read the research results
    research_file = "projects_needing_research.csv"
    
    try:
        with open(research_file, 'r') as f:
            reader = csv.DictReader(f)
            research_data = list(reader)
    except FileNotFoundError:
        print(f"Error: {research_file} not found")
        print("Run manual_research_system.py first")
        return
    
    # Read the main data
    main_file = "australia_battery_storage_with_coords.csv"
    with open(main_file, 'r') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        main_data = list(reader)
    
    # Count updates
    updates = 0
    
    for research_row in research_data:
        idx = int(research_row['index'])
        new_lat = research_row['new_latitude'].strip()
        new_lon = research_row['new_longitude'].strip()
        new_state = research_row['new_state'].strip()
        
        if new_lat and new_lon:
            # Update main data
            main_data[idx]['latitude'] = new_lat
            main_data[idx]['longitude'] = new_lon
            updates += 1
            
            if new_state:
                main_data[idx]['state'] = new_state
    
    if updates > 0:
        # Save updated data
        output_file = "australia_battery_storage_UPDATED.csv"
        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(main_data)
        
        print(f"Updated {updates} projects")
        print(f"Saved to {output_file}")
        
        # Create map
        print("Creating updated map...")
        import subprocess
        subprocess.run(['python3', 'create_final_map.py'])
        
        print(f"To view map: xdg-open FINAL_COMPLETE_MAP.html")
    else:
        print("No updates found in research file")
        print("Fill in new_latitude and new_longitude columns in projects_needing_research.csv")

if __name__ == "__main__":
    update_coordinates()
'''

with open("update_research.py", "w") as f:
    f.write(update_script)

print(f"✓ Created update script: update_research.py")

print("\n" + "="*60)
print("MANUAL RESEARCH SYSTEM READY!")
print("="*60)

print(f"""
NEXT STEPS:

1. REVIEW the research guide:
   cat {research_file}

2. OPEN the research list in spreadsheet:
   - Open 'projects_needing_research.csv' in LibreOffice Calc or Excel
   - Or use: libreoffice --calc projects_needing_research.csv

3. RESEARCH each project:
   - Column G: suggested_search - Use this search query
   - Find the suburb/town location
   - Get coordinates (latitude, longitude)
   - Fill in columns H, I, J (new_latitude, new_longitude, new_state)

4. UPDATE the data:
   python3 update_research.py

5. VIEW the updated map:
   xdg-open FINAL_COMPLETE_MAP.html

WORKFLOW:
---------
1. Research 10-20 projects at a time
2. Fill in the CSV
3. Run update_research.py
4. Check the map
5. Repeat

This is a manual but ACCURATE approach.
You'll get real coordinates based on actual locations, not placeholder data.
""")