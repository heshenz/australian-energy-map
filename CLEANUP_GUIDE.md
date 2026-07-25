# Cleanup Guide

## Manual Cleanup Instructions

Run these commands to clean up the workspace:

```bash
# Move to project directory
cd /home/MiniTun/Documents/MAI\ capital/bot_space/battery_storage_project

# Create archive directory
mkdir -p archive

# Move duplicate files to archive
mv australia_battery_storage_BACKUP.csv archive/
mv australia_battery_storage_UPDATED.csv archive/
mv FINAL_COMPLETE_MAP_IMPROVED.html archive/
mv FINAL_COMPLETE_MAP_NO_CLUSTER.html archive/
mv FINAL_COMPLETE_MAP_WITH_DARKMODE.html archive/
mv FINAL_MAP.html archive/

# Move duplicate scripts to archive
mv create_final_map_IMPROVED.py archive/
mv create_final_map_NO_CLUSTER.py archive/
mv create_final_map_WITH_DARKMODE.py archive/

# Move duplicate summaries to archive
mv final_map_summary_IMPROVED.json archive/
mv final_map_summary_NO_CLUSTER.json archive/
mv final_map_summary_WITH_DARKMODE.json archive/

# Move documentation files to archive
mv CLEANUP_SUMMARY.md archive/
mv DARK_MODE_SUMMARY.md archive/
mv FINAL_IMPROVEMENTS.md archive/
mv MAP_IMPROVEMENTS_SUMMARY.md archive/
mv ESSENTIAL_FILES.md archive/

# Move other files to archive
mv Australia_terminals.csv archive/
mv Australia_terminals_map.html archive/
```

## After Cleanup

### Essential Files (Keep These):
1. `australia_battery_storage_with_coords.csv` - Main battery data
2. `all_australian_terminals.csv` - Terminal data
3. `victoria_terminals_aemo.csv` - Victoria terminals
4. `update_coords_FINAL.py` - Coordinate update script
5. `create_final_map.py` - Main map script (with dark mode)
6. `FINAL_COMPLETE_MAP.html` - Final interactive map
7. `final_map_summary.json` - Statistics
8. `README.md` - Documentation
9. `requirements.txt` - Dependencies
10. `run.sh` - Linux run script
11. `run.bat` - Windows run script

### Archive Contents:
All other files moved to `archive/` directory for reference.

## Workspace Organization

```
battery_storage_project/
├── australia_battery_storage_with_coords.csv
├── all_australian_terminals.csv
├── victoria_terminals_aemo.csv
├── update_coords_FINAL.py
├── create_final_map.py
├── FINAL_COMPLETE_MAP.html
├── final_map_summary.json
├── README.md
├── requirements.txt
├── run.sh
├── run.bat
├── archive/ (all other files)
├── clean_workspace/ (cross-platform workspace)
├── folium_env/ (virtual environment)
├── venv/ (virtual environment)
└── venv2/ (virtual environment)
```