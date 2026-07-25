#!/bin/bash

echo "Australian Battery Storage & Terminals Project"
echo "=============================================="
echo ""

echo "Step 1: Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 not found!"
    echo "Please install Python3:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-pip"
    echo "  macOS: brew install python3"
    echo "  Other: https://www.python.org/downloads/"
    exit 1
fi

echo "Python3 found. Checking dependencies..."
pip3 install pandas folium --quiet

echo ""
echo "Step 2: Updating coordinates..."
python3 update_coords_FINAL.py

echo ""
echo "Step 3: Creating interactive map..."
python3 create_final_map.py

echo ""
echo "Step 4: Opening map in browser..."
if [ -f "FINAL_MAP.html" ]; then
    if command -v xdg-open &> /dev/null; then
        xdg-open FINAL_MAP.html &
        echo "Map opened in default browser."
    elif command -v open &> /dev/null; then
        open FINAL_MAP.html &
        echo "Map opened in default browser."
    else
        echo "Please open FINAL_MAP.html in your web browser."
    fi
else
    echo "ERROR: FINAL_MAP.html not created!"
fi

echo ""
echo "Project completed successfully!"
echo ""
echo "Files created:"
echo "- FINAL_MAP.html (interactive map)"
echo "- Australia_terminals.csv (processed terminals)"
echo "- Australia_terminals_map.html (terminals map)"
echo ""
echo "To run again, execute: ./run_linux.sh"
echo ""