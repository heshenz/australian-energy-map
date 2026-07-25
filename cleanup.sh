#!/bin/bash
# Cleanup script for battery storage project
# Moves non-essential files to archive

echo "Cleaning up battery storage project..."

# Create archive directory if it doesn't exist
mkdir -p archive

# Move duplicate/backup files to archive
echo "Moving duplicate files to archive..."
mv -f australia_battery_storage_BACKUP.csv archive/ 2>/dev/null
mv -f australia_battery_storage_UPDATED.csv archive/ 2>/dev/null
mv -f FINAL_COMPLETE_MAP_IMPROVED.html archive/ 2>/dev/null
mv -f FINAL_COMPLETE_MAP_NO_CLUSTER.html archive/ 2>/dev/null
mv -f FINAL_COMPLETE_MAP_WITH_DARKMODE.html archive/ 2>/dev/null
mv -f FINAL_MAP.html archive/ 2>/dev/null

# Move duplicate scripts to archive
echo "Moving duplicate scripts to archive..."
mv -f create_final_map_IMPROVED.py archive/ 2>/dev/null
mv -f create_final_map_NO_CLUSTER.py archive/ 2>/dev/null
mv -f create_final_map_WITH_DARKMODE.py archive/ 2>/dev/null

# Move duplicate summaries to archive
echo "Moving duplicate summaries to archive..."
mv -f final_map_summary_IMPROVED.json archive/ 2>/dev/null
mv -f final_map_summary_NO_CLUSTER.json archive/ 2>/dev/null
mv -f final_map_summary_WITH_DARKMODE.json archive/ 2>/dev/null

# Move documentation files to archive
echo "Moving documentation files to archive..."
mv -f CLEANUP_SUMMARY.md archive/ 2>/dev/null
mv -f DARK_MODE_SUMMARY.md archive/ 2>/dev/null
mv -f FINAL_IMPROVEMENTS.md archive/ 2>/dev/null
mv -f MAP_IMPROVEMENTS_SUMMARY.md archive/ 2>/dev/null
mv -f ESSENTIAL_FILES.md archive/ 2>/dev/null

# Move other files to archive
echo "Moving other files to archive..."
mv -f Australia_terminals.csv archive/ 2>/dev/null
mv -f Australia_terminals_map.html archive/ 2>/dev/null

echo ""
echo "Cleanup complete!"
echo ""
echo "Essential files remaining:"
echo "1. australia_battery_storage_with_coords.csv"
echo "2. all_australian_terminals.csv"
echo "3. victoria_terminals_aemo.csv"
echo "4. update_coords_FINAL.py"
echo "5. create_final_map.py"
echo "6. FINAL_COMPLETE_MAP.html"
echo "7. final_map_summary.json"
echo "8. README.md"
echo "9. requirements.txt"
echo "10. run.sh"
echo "11. run.bat"
echo ""
echo "Non-essential files moved to: archive/"