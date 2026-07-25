#!/bin/bash
# Cleanup script for virtual environments

echo "Cleaning up virtual environments..."
rm -rf venv venv2 2>/dev/null
echo "Cleanup complete!"

echo ""
echo "Files created:"
echo "1. interactive_map_final.html - Main interactive map"
echo "2. australia_battery_storage_with_coords.csv - Battery data with coordinates"
echo "3. map_data.json - Complete dataset"
echo ""
echo "To view the map: open interactive_map_final.html in any web browser"