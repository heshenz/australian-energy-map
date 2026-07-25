@echo off
echo Australian Battery Storage & Terminals Project
echo ==============================================
echo.

echo Step 1: Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo Python found. Checking dependencies...
pip install pandas folium --quiet

echo.
echo Step 2: Updating coordinates...
python update_coords_FINAL.py

echo.
echo Step 3: Creating interactive map...
python create_final_map.py

echo.
echo Step 4: Opening map in browser...
if exist FINAL_MAP.html (
    start FINAL_MAP.html
    echo Map opened in default browser.
) else (
    echo ERROR: FINAL_MAP.html not created!
)

echo.
echo Project completed successfully!
echo.
echo Files created:
echo - FINAL_MAP.html (interactive map)
echo - Australia_terminals.csv (processed terminals)
echo.
echo Press any key to exit...
pause >nul