#!/usr/bin/env python3
"""
Quick start research - identify projects with clear location names.
"""

import csv

print("="*60)
print("QUICK START RESEARCH")
print("="*60)
print("Identifying projects with clear location names in their titles")
print("="*60)

# Read the CSV file
input_file = "australia_battery_storage_with_coords.csv"

data = []
with open(input_file, 'r') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for row in reader:
        data.append(row)

print(f"Loaded {len(data)} projects")

# Common Australian locations
known_locations = {
    # Major cities
    'Adelaide': {'lat': -34.9285, 'lon': 138.6007, 'state': 'SA'},
    'Melbourne': {'lat': -37.8136, 'lon': 144.9631, 'state': 'VIC'},
    'Sydney': {'lat': -33.8688, 'lon': 151.2093, 'state': 'NSW'},
    'Brisbane': {'lat': -27.4698, 'lon': 153.0251, 'state': 'QLD'},
    'Perth': {'lat': -31.9505, 'lon': 115.8605, 'state': 'WA'},
    'Hobart': {'lat': -42.8821, 'lon': 147.3272, 'state': 'TAS'},
    'Darwin': {'lat': -12.4634, 'lon': 130.8456, 'state': 'NT'},
    'Canberra': {'lat': -35.2809, 'lon': 149.1300, 'state': 'ACT'},
    
    # Regional cities
    'Newcastle': {'lat': -32.9283, 'lon': 151.7817, 'state': 'NSW'},
    'Wollongong': {'lat': -34.4248, 'lon': 150.8931, 'state': 'NSW'},
    'Geelong': {'lat': -38.1499, 'lon': 144.3617, 'state': 'VIC'},
    'Gold Coast': {'lat': -28.0167, 'lon': 153.4000, 'state': 'QLD'},
    'Sunshine Coast': {'lat': -26.6500, 'lon': 153.0667, 'state': 'QLD'},
    'Cairns': {'lat': -16.9203, 'lon': 145.7710, 'state': 'QLD'},
    'Townsville': {'lat': -19.2590, 'lon': 146.8169, 'state': 'QLD'},
    'Alice Springs': {'lat': -23.6980, 'lon': 133.8807, 'state': 'NT'},
    'Broken Hill': {'lat': -31.9559, 'lon': 141.4651, 'state': 'NSW'},
    'Mildura': {'lat': -34.1856, 'lon': 142.1625, 'state': 'VIC'},
    'Wagga Wagga': {'lat': -35.1089, 'lon': 147.3708, 'state': 'NSW'},
    'Albury': {'lat': -36.0748, 'lon': 146.9240, 'state': 'NSW'},
    
    # Common battery project locations
    'Ballarat': {'lat': -37.5622, 'lon': 143.8503, 'state': 'VIC'},
    'Bendigo': {'lat': -36.7582, 'lon': 144.2802, 'state': 'VIC'},
    'Goulburn': {'lat': -34.7544, 'lon': 149.7206, 'state': 'NSW'},
    'Tamworth': {'lat': -31.0906, 'lon': 150.9292, 'state': 'NSW'},
    'Orange': {'lat': -33.2833, 'lon': 149.1000, 'state': 'NSW'},
    'Dubbo': {'lat': -32.2569, 'lon': 148.6011, 'state': 'NSW'},
    'Armidale': {'lat': -30.5142, 'lon': 151.6644, 'state': 'NSW'},
    'Lismore': {'lat': -28.8139, 'lon': 153.2778, 'state': 'NSW'},
    'Coffs Harbour': {'lat': -30.2967, 'lon': 153.1133, 'state': 'NSW'},
    'Port Macquarie': {'lat': -31.4333, 'lon': 152.9167, 'state': 'NSW'},
    'Nowra': {'lat': -34.8833, 'lon': 150.6000, 'state': 'NSW'},
    'Bathurst': {'lat': -33.4167, 'lon': 149.5806, 'state': 'NSW'},
    
    # Western Australia
    'Fremantle': {'lat': -32.0569, 'lon': 115.7439, 'state': 'WA'},
    'Mandurah': {'lat': -32.5333, 'lon': 115.7167, 'state': 'WA'},
    'Bunbury': {'lat': -33.3333, 'lon': 115.6333, 'state': 'WA'},
    'Geraldton': {'lat': -28.7772, 'lon': 114.6147, 'state': 'WA'},
    'Kalgoorlie': {'lat': -30.7494, 'lon': 121.4658, 'state': 'WA'},
    'Albany': {'lat': -35.0269, 'lon': 117.8833, 'state': 'WA'},
    
    # South Australia
    'Mount Gambier': {'lat': -37.8314, 'lon': 140.7653, 'state': 'SA'},
    'Whyalla': {'lat': -33.0333, 'lon': 137.5833, 'state': 'SA'},
    'Port Augusta': {'lat': -32.4900, 'lon': 137.7644, 'state': 'SA'},
    'Port Lincoln': {'lat': -34.7333, 'lon': 135.8667, 'state': 'SA'},
    'Port Pirie': {'lat': -33.1911, 'lon': 138.0169, 'state': 'SA'},
    
    # Queensland
    'Toowoomba': {'lat': -27.5667, 'lon': 151.9500, 'state': 'QLD'},
    'Rockhampton': {'lat': -23.3783, 'lon': 150.5136, 'state': 'QLD'},
    'Mackay': {'lat': -21.1411, 'lon': 149.1861, 'state': 'QLD'},
    'Bundaberg': {'lat': -24.8667, 'lon': 152.3500, 'state': 'QLD'},
    'Hervey Bay': {'lat': -25.2878, 'lon': 152.8903, 'state': 'QLD'},
    'Gladstone': {'lat': -23.8411, 'lon': 151.2536, 'state': 'QLD'},
    
    # Victoria
    'Shepparton': {'lat': -36.3811, 'lon': 145.3992, 'state': 'VIC'},
    'Wodonga': {'lat': -36.1214, 'lon': 146.8881, 'state': 'VIC'},
    'Warrnambool': {'lat': -38.3833, 'lon': 142.4833, 'state': 'VIC'},
    'Traralgon': {'lat': -38.1953, 'lon': 146.5417, 'state': 'VIC'},
    'Morwell': {'lat': -38.2333, 'lon': 146.4000, 'state': 'VIC'},
    'Sale': {'lat': -38.1103, 'lon': 147.0683, 'state': 'VIC'},
    
    # Tasmania
    'Launceston': {'lat': -41.4419, 'lon': 147.1450, 'state': 'TAS'},
    'Devonport': {'lat': -41.1806, 'lon': 146.3464, 'state': 'TAS'},
    'Burnie': {'lat': -41.0528, 'lon': 145.9069, 'state': 'TAS'},
    
    # Northern Territory
    'Katherine': {'lat': -14.4667, 'lon': 132.2667, 'state': 'NT'},
    'Alice': {'lat': -23.6980, 'lon': 133.8807, 'state': 'NT'},
    
    # Common regions/areas
    'Riverina': {'lat': -35.0000, 'lon': 146.0000, 'state': 'NSW'},
    'Murray': {'lat': -35.5500, 'lon': 144.9500, 'state': 'NSW'},
    'Hunter': {'lat': -32.9167, 'lon': 151.7500, 'state': 'NSW'},
    'Illawarra': {'lat': -34.4250, 'lon': 150.8931, 'state': 'NSW'},
    'Central Coast': {'lat': -33.3000, 'lon': 151.2000, 'state': 'NSW'},
    'Blue Mountains': {'lat': -33.7000, 'lon': 150.3000, 'state': 'NSW'},
    'Snowy': {'lat': -36.5000, 'lon': 148.3000, 'state': 'NSW'},
    'Alps': {'lat': -36.5000, 'lon': 148.3000, 'state': 'NSW'},
}

# Find projects with location names
easy_projects = []
for i, row in enumerate(data):
    title = row.get('title', '').strip()
    state = row.get('state', 'Unknown').strip()
    lat = row.get('latitude', '').strip()
    lon = row.get('longitude', '').strip()
    
    # Check if coordinates are suspicious
    suspicious = False
    if lat and lon:
        try:
            lat_val = float(lat)
            lon_val = float(lon)
            if (-26 < lat_val < -24) and (134 < lon_val < 136):
                suspicious = True
        except:
            suspicious = True
    
    # Look for location names in title
    found_location = None
    for location, coords in known_locations.items():
        if location.lower() in title.lower():
            found_location = location
            break
    
    if found_location and suspicious:
        easy_projects.append({
            'index': i,
            'title': title,
            'current_state': state,
            'found_location': found_location,
            'suggested_lat': known_locations[found_location]['lat'],
            'suggested_lon': known_locations[found_location]['lon'],
            'suggested_state': known_locations[found_location]['state']
        })

print(f"\nFound {len(easy_projects)} projects with clear location names")
print("These are EASY to fix - just use the coordinates for the location")

# Create quick fix CSV
quick_fix_file = "quick_fix_projects.csv"
with open(quick_fix_file, 'w', newline='') as f:
    fieldnames = ['index', 'title', 'current_state', 'found_location', 
                  'suggested_latitude', 'suggested_longitude', 'suggested_state',
                  'use_suggestion', 'notes']
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    
    for project in easy_projects:
        writer.writerow({
            'index': project['index'],
            'title': project['title'],
            'current_state': project['current_state'],
            'found_location': project['found_location'],
            'suggested_latitude': project['suggested_lat'],
            'suggested_longitude': project['suggested_lon'],
            'suggested_state': project['suggested_state'],
            'use_suggestion': 'YES',  # Default to yes
            'notes': f"Project name contains '{project['found_location']}'"
        })

print(f"✓ Created quick fix file: {quick_fix_file}")

# Create quick fix script
quick_fix_script = '''#!/usr/bin/env python3
"""
Quick fix - apply suggested coordinates for easy projects.
"""

import csv

def apply_quick_fix():
    # Read quick fix suggestions
    quick_fix_file = "quick_fix_projects.csv"
    
    try:
        with open(quick_fix_file, 'r') as f:
            reader = csv.DictReader(f)
            quick_fix_data = list(reader)
    except FileNotFoundError:
        print(f"Error: {quick_fix_file} not found")
        print("Run quick_start_research.py first")
        return
    
    # Read main data
    main_file = "australia_battery_storage_with_coords.csv"
    with open(main_file, 'r') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        main_data = list(reader)
    
    # Apply fixes
    fixes_applied = 0
    
    for fix in quick_fix_data:
        if fix['use_suggestion'].strip().upper() == 'YES':
            idx = int(fix['index'])
            suggested_lat = fix['suggested_latitude'].strip()
            suggested_lon = fix['suggested_longitude'].strip()
            suggested_state = fix['suggested_state'].strip()
            
            if suggested_lat and suggested_lon:
                # Update main data
                main_data[idx]['latitude'] = suggested_lat
                main_data[idx]['longitude'] = suggested_lon
                
                # Update state if it was Unknown
                if main_data[idx]['state'] == 'Unknown' and suggested_state:
                    main_data[idx]['state'] = suggested_state
                
                fixes_applied += 1
                print(f"Fixed: {fix['title']} → {fix['found_location']}")
    
    if fixes_applied > 0:
        # Save updated data
        output_file = "australia_battery_storage_QUICK_FIXED.csv"
        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(main_data)
        
        print(f"\nApplied {fixes_applied} quick fixes")
        print(f"Saved to {output_file}")
        
        # Update the main file
        with open(main_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(main_data)
        
        print(f"Also updated main file: {main_file}")
        
        # Create map
        print("\nCreating updated map...")
        import subprocess
        subprocess.run(['python3', 'create_final_map.py'])
        
        print(f"\nTo view map: xdg-open FINAL_COMPLETE_MAP.html")
    else:
        print("No fixes applied")
        print("Set 'use_suggestion' column to 'YES' for projects you want to fix")

if __name__ == "__main__":
    apply_quick_fix()
'''

with open("apply_quick_fix.py", "w") as f:
    f.write(quick_fix_script)

print(f"✓ Created quick fix script: apply_quick_fix.py")

# Show some examples
print("\n" + "="*60)
print("EASY PROJECTS TO FIX (Examples):")
print("="*60)

for i, project in enumerate(easy_projects[:20]):  # Show first 20
    print(f"{i+1}. {project['title']}")
    print(f"   Contains: '{project['found_location']}'")
    print(f"   Suggested: ({project['suggested_lat']:.4f}, {project['suggested_lon']:.4f}) - {project['suggested_state']}")
    print()

print(f"\nTotal easy projects: {len(easy_projects)}")
print(f"That's {len(easy_projects)/len(projects_to_research)*100:.1f}% of projects needing research")

print("\n" + "="*60)
print("QUICK START INSTRUCTIONS:")
print("="*60)
print(f"""
1. REVIEW the easy projects:
   libreoffice --calc quick_fix_projects.csv

2. For each project:
   - Column H (use_suggestion): Set to 'YES' to use the suggestion
   - Or set to 'NO' if you want to research manually
   - Add any notes in column I

3. APPLY the quick fixes:
   python3 apply_quick_fix.py

4. VIEW the updated map:
   xdg-open FINAL_COMPLETE_MAP.html

This will fix {len(easy_projects)} projects instantly!
The rest will need manual research.

After quick fixes, run:
   python3 manual_research_system.py
To get a guide for the remaining projects.
""")