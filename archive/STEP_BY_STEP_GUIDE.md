# STEP-BY-STEP GUIDE
## How to Complete the Battery Research Properly

### THE PROBLEM:
You have 278 battery projects, but:
- 87 have real coordinates
- 191 have placeholder coordinates (-25, 135) - WRONG!
- Most have "Unknown" state

### THE SOLUTION:
Manual research based on actual suburb/town locations.

---

## STEP 1: QUICK FIXES (5 minutes)
Fix the easy projects first:

```bash
cd "/home/MiniTun/Documents/MAI capital/bot_space/battery_storage_project"

# 1. See which projects are easy to fix
python3 quick_start_research.py

# 2. Open the quick fix file
libreoffice --calc quick_fix_projects.csv
```
**In the spreadsheet:**
- Look at the 6 easy projects
- Column H (`use_suggestion`): Set to `YES` for all
- Save the file

```bash
# 3. Apply the quick fixes
python3 apply_quick_fix.py

# 4. View the updated map
xdg-open FINAL_COMPLETE_MAP.html
```

**Result:** 6 projects fixed instantly!

---

## STEP 2: MANUAL RESEARCH SYSTEM
For the remaining 185 projects:

```bash
# 1. Generate research guide
python3 manual_research_system.py

# 2. Open research guide
cat manual_research_guide.md

# 3. Open research spreadsheet
libreoffice --calc projects_needing_research.csv
```

## STEP 3: HOW TO RESEARCH
For each project in the spreadsheet:

### Column G: `suggested_search`
Use this search query in Google:
- Example: "Darwin battery location Australia"

### Find the actual location:
1. **Search** the query
2. **Look for** news articles about the project
3. **Find** the suburb/town where it's located
4. **Get coordinates** for that suburb

### How to get coordinates:
**Google Maps:**
1. Go to https://maps.google.com
2. Search for the suburb/town
3. Right-click on the location
4. Click "What's here?"
5. Get coordinates from the popup

**OpenStreetMap:**
1. Go to https://www.openstreetmap.org
2. Search for location
3. Right-click → "Show address"
4. Get coordinates from URL

### Fill in the spreadsheet:
- **Column H:** `new_latitude` (e.g., -12.4634)
- **Column I:** `new_longitude` (e.g., 130.8456)
- **Column J:** `new_state` (e.g., NT)
- **Column K:** `notes` (any notes)

---

## STEP 4: BATCH RESEARCH METHOD
Research in batches of 10-20 projects:

1. **Pick a state** (e.g., all NSW projects)
2. **Research all at once**
3. **Fill in the spreadsheet**
4. **Apply updates**
5. **Check the map**

### Example workflow:
```bash
# Research 10 NSW projects
# Fill in spreadsheet

# Apply updates
python3 update_research.py

# Check map
xdg-open FINAL_COMPLETE_MAP.html

# Repeat for next batch
```

---

## STEP 5: COMMON LOCATIONS
Look for these patterns in project names:

### Easy to find:
- **"Darwin"** → Northern Territory (-12.4634, 130.8456)
- **"Kwinana"** → Western Australia, near Perth
- **"Ballarat"** → Victoria (-37.5622, 143.8503)
- **"Broken Hill"** → NSW (-31.9559, 141.4651)
- **"Mount Piper"** → NSW (search for exact location)

### Look for state clues:
- **"NSW"** in name → New South Wales
- **"VIC"** in name → Victoria
- **"QLD"** in name → Queensland
- **"WA"** in name → Western Australia
- **"SA"** in name → South Australia
- **"TAS"** in name → Tasmania
- **"NT"** in name → Northern Territory
- **"ACT"** in name → Australian Capital Territory

---

## STEP 6: VERIFICATION
After each batch:

1. **Run the update:**
   ```bash
   python3 update_research.py
   ```

2. **Check the map:**
   ```bash
   xdg-open FINAL_COMPLETE_MAP.html
   ```

3. **Verify:**
   - Projects appear in correct state
   - Not clustered in middle of Australia
   - Spread out across the country

---

## STEP 7: FINAL RESULT
When all projects are researched:

1. **Complete dataset** with real coordinates
2. **Accurate map** showing all locations
3. **Correct states** for all projects
4. **No more placeholder** coordinates

---

## TIME ESTIMATE:
- **Quick fixes:** 5 minutes (6 projects)
- **Manual research:** 3-5 minutes per project
- **Total for 185 projects:** 9-15 hours
- **Recommended:** 1-2 hours per day for 1-2 weeks

---

## START NOW:
```bash
cd "/home/MiniTun/Documents/MAI capital/bot_space/battery_storage_project"

# Step 1: Quick fixes
python3 quick_start_research.py
libreoffice --calc quick_fix_projects.csv
# Set all 'use_suggestion' to YES, save
python3 apply_quick_fix.py
xdg-open FINAL_COMPLETE_MAP.html

# Step 2: Manual research
python3 manual_research_system.py
libreoffice --calc projects_needing_research.csv
# Research 10 projects, fill in coordinates
python3 update_research.py
xdg-open FINAL_COMPLETE_MAP.html
```

---

## WHY THIS WORKS:
1. **Accurate** - Real coordinates based on actual locations
2. **Manual** - No unreliable APIs
3. **Systematic** - Batch processing
4. **Verifiable** - Check results on map immediately

This completes the research properly, fixing the placeholder coordinates issue.