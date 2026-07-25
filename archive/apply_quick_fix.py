#!/usr/bin/env python3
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
        
        print(f"
Applied {fixes_applied} quick fixes")
        print(f"Saved to {output_file}")
        
        # Update the main file
        with open(main_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(main_data)
        
        print(f"Also updated main file: {main_file}")
        
        # Create map
        print("
Creating updated map...")
        import subprocess
        subprocess.run(['python3', 'create_final_map.py'])
        
        print(f"
To view map: xdg-open FINAL_COMPLETE_MAP.html")
    else:
        print("No fixes applied")
        print("Set 'use_suggestion' column to 'YES' for projects you want to fix")

if __name__ == "__main__":
    apply_quick_fix()
