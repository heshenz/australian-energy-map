#!/bin/bash
# RUN ME FIRST - Complete battery research system

echo "=================================================="
echo "AUSTRALIAN BATTERY STORAGE RESEARCH SYSTEM"
echo "=================================================="
echo ""

# Check Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    exit 1
fi

echo "1. Analyzing current data coverage..."
python3 analyze_coverage.py

echo ""
echo "2. Creating current map with available data..."
python3 create_map_with_what_we_have.py

echo ""
echo "3. Starting research on missing coordinates..."
echo "   This will research projects with missing or suspicious coordinates."
echo "   Press Ctrl+C to stop at any time."
echo ""
read -p "Press Enter to start research, or Ctrl+C to cancel..."

python3 start_research_now.py

echo ""
echo "4. Creating updated map..."
python3 create_map_with_what_we_have.py

echo ""
echo "=================================================="
echo "RESEARCH COMPLETE!"
echo "=================================================="
echo ""
echo "To view the updated map:"
echo "  xdg-open CURRENT_MAP.html"
echo ""
echo "Files created:"
echo "  - CURRENT_MAP.html (interactive map)"
echo "  - current_map_summary.json (data summary)"
echo ""
echo "To research more projects, run:"
echo "  python3 start_research_now.py"
echo ""
echo "To create a fresh map anytime:"
echo "  python3 create_map_with_what_we_have.py"