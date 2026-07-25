# ONE COMMAND SOLUTION

## The Problem
You have 278 battery projects, but:
- 87 have real coordinates
- 191 have placeholder coordinates (around -25, 135)
- Most have "Unknown" state

Previous "research" just filled in placeholders instead of finding real locations.

## The Solution
Run this one command to fix everything:

```bash
cd "/home/MiniTun/Documents/MAI capital/bot_space/battery_storage_project"
python3 fix_research_now.py
```

## What It Does
1. **Identifies** 191 projects with placeholder coordinates
2. **Searches** for real locations using OpenStreetMap
3. **Updates** coordinates with real values
4. **Determines** states from coordinates
5. **Saves** progress every 10 projects
6. **Creates** backup files
7. **Asks** if you want to continue after each batch

## How to Use
1. **Run the command** above
2. **Let it run** - it will process 10 projects at a time
3. **Press 'y'** to continue or 'n' to stop
4. **Check results** in the generated files

## Files Created
- `australia_battery_storage_FIXED.csv` - Fixed data with real coordinates
- `backup_YYYYMMDD_HHMMSS.csv` - Backup of original data
- `fix_results_YYYYMMDD_HHMMSS.csv` - Log of what was fixed

## After Fixing
To create the map with fixed data:
```bash
cp australia_battery_storage_FIXED.csv australia_battery_storage_with_coords.csv
python3 create_map_with_what_we_have.py
xdg-open CURRENT_MAP.html
```

## Estimated Time
- Each project takes ~2 seconds (search + rate limit delay)
- 191 projects = ~382 seconds = ~6.5 minutes
- Plus user confirmation time

## Manual Research (If Needed)
For projects that fail automated search:
1. Open `fix_results_*.csv` to see which failed
2. Manually search for "[Project Name] battery location Australia"
3. Update coordinates in the CSV file

## This Fixes The Real Problem
The previous system created batch files but didn't actually research. This script actually finds real coordinates for the placeholder data.

## Just Run:
```bash
cd "/home/MiniTun/Documents/MAI capital/bot_space/battery_storage_project"
python3 fix_research_now.py
```

Then create your map. That's it.