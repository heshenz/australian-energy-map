#!/usr/bin/env python3
"""
Run the complete final map system creation.
This script coordinates all the steps to create the JSON-based map system.
"""

import subprocess
import sys
import os
from datetime import datetime

def run_command(cmd, description):
    """Run a command and print status"""
    print(f"\n{'='*60}")
    print(f"Step: {description}")
    print(f"Command: {cmd}")
    print(f"{'='*60}")
    
    try:
        # For Python scripts, run them directly
        if cmd.endswith('.py'):
            result = subprocess.run([sys.executable, cmd], 
                                  capture_output=True, 
                                  text=True,
                                  cwd=os.path.dirname(os.path.abspath(__file__)))
        else:
            result = subprocess.run(cmd, shell=True, 
                                  capture_output=True, 
                                  text=True,
                                  cwd=os.path.dirname(os.path.abspath(__file__)))
        
        if result.returncode == 0:
            print("✓ Success")
            if result.stdout:
                print(f"Output:\n{result.stdout}")
        else:
            print(f"✗ Failed with code {result.returncode}")
            if result.stderr:
                print(f"Error:\n{result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ Exception: {e}")
        return False
    
    return True

def main():
    print("="*60)
    print("AUSTRALIAN BATTERY STORAGE - FINAL MAP SYSTEM CREATION")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Step 1: Update remaining projects
    if not run_command("update_remaining_projects.py", "Update remaining projects with coordinates"):
        print("Warning: Project update failed, but continuing...")
    
    # Step 2: Create JSON data files
    if not run_command("create_map_json.py", "Create JSON data files"):
        print("Error: JSON creation failed")
        return
    
    # Step 3: Create summary
    print(f"\n{'='*60}")
    print("Step: Create final summary")
    print(f"{'='*60}")
    
    # Create a simple summary
    summary = f"""=== Australian Battery Storage Map System ===
Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

FILES CREATED:
1. Data Files:
   - australia_battery_storage_ALL_RESEARCHED.csv
   - battery_projects_data.json
   - terminal_stations_data.json
   - map_data_summary.json

2. Map Files:
   - json_based_map.html (main interactive map)
   - manual_map.html (simple map)

3. Documentation:
   - README_FINAL_MAP_SYSTEM.md
   - FINAL_RESEARCH_SUMMARY.md

4. Scripts:
   - create_map_json.py
   - update_remaining_projects.py
   - run_final_system.py

HOW TO USE:
1. Open 'json_based_map.html' in a web browser
2. The map loads data from JSON files automatically
3. Toggle layers using buttons in the top-left panel
4. Click markers for detailed information

TROUBLESHOOTING:
- If map doesn't load, check browser console (F12)
- Verify JSON files exist and are valid
- All files must be in the same directory

RESEARCH STATUS:
- JSON-based system makes updates easy
- Data can be modified in CSV or JSON format
- Map automatically reflects data changes
"""
    
    with open("SYSTEM_README.txt", "w") as f:
        f.write(summary)
    
    print("✓ Created SYSTEM_README.txt")
    
    # Final message
    print(f"\n{'='*60}")
    print("FINAL MAP SYSTEM CREATION COMPLETE")
    print(f"{'='*60}")
    print("\nNext steps:")
    print("1. Open 'json_based_map.html' in a web browser")
    print("2. Review the map for any issues")
    print("3. Check 'FINAL_RESEARCH_SUMMARY.md' for statistics")
    print("\nThe JSON-based system is now ready for use!")
    print("All data is loaded from JSON files, making updates easy.")

if __name__ == "__main__":
    main()