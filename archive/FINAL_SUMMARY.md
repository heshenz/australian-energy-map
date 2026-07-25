# Battery Storage - Terminal Station Correlation Analysis
## Final Summary Report

### Executive Summary

This analysis examines the relationship between battery storage projects and terminal stations across Australia. The dataset includes **278 battery storage projects** with a total capacity of **62,412.7 MW** and **46 terminal stations** from the national high voltage substations database.

### Key Findings

#### 1. Battery Storage Projects
- **Total Projects**: 278
- **Total Capacity**: 62,412.7 MW
- **Status Distribution**:
  - Announced: 85 projects (30.6%)
  - Construction: 83 projects (29.9%)
  - Operating: 65 projects (23.4%)
  - Proposed: 43 projects (15.5%)
  - Unknown: 2 projects (0.7%)

#### 2. Terminal Stations
- **Total Terminals**: 46
- **Operational Status**: 45 operational, 1 non-operational
- **Voltage Distribution**:
  - 132 kV: 15 terminals (32.6%) - Most common
  - 330 kV: 14 terminals (30.4%)
  - 220 kV: 6 terminals (13.0%)
  - 110 kV: 5 terminals (10.9%)
  - 275 kV: 3 terminals (6.5%)
  - 400 kV, 500 kV, 66 kV: 1 each (2.2% each)

#### 3. Geographic Distribution

**Battery Projects by State (estimated from project names):**
- Western Australia: 28 projects
- South Australia: 2 projects
- Victoria: 1 project
- New South Wales: 1 project
- Unknown/Other: 246 projects

**Terminal Stations by State:**
- Western Australia: 23 terminals (50.0%)
- Queensland: 8 terminals (17.4%)
- Victoria: 5 terminals (10.9%)
- New South Wales: 4 terminals (8.7%)
- Tasmania: 4 terminals (8.7%)
- South Australia: 2 terminals (4.3%)

#### 4. Capacity Analysis
Battery projects show strong growth in larger capacities:
- **200+ MW**: 116 projects (41.7%)
- **100-200 MW**: 56 projects (20.1%)
- **10-50 MW**: 54 projects (19.4%)
- **50-100 MW**: 41 projects (14.7%)
- **0-10 MW**: 4 projects (1.4%)
- **Unknown**: 7 projects (2.5%)

### State-Level Insights

#### Western Australia
- **Battery Projects**: 28
- **Terminal Stations**: 23
- **Ratio**: 1.22 (highest battery-to-terminal ratio)
- **Analysis**: Strong alignment with 23 terminals supporting battery development

#### South Australia
- **Battery Projects**: 2 (likely undercounted)
- **Terminal Stations**: 2
- **Ratio**: 1.00
- **Analysis**: Known for high renewable penetration, may have more batteries than detected

#### Victoria
- **Battery Projects**: 1 (likely undercounted)
- **Terminal Stations**: 5
- **Ratio**: 0.20
- **Analysis**: Significant terminal infrastructure with room for more battery connections

#### New South Wales
- **Battery Projects**: 1 (likely undercounted)
- **Terminal Stations**: 4
- **Ratio**: 0.25
- **Analysis**: Major grid with substantial battery potential

### Voltage-Level Analysis

Terminal stations are distributed across voltage levels suitable for different battery applications:
- **132 kV and 330 kV**: Most common (63% combined), suitable for large-scale grid batteries
- **110 kV and 220 kV**: Good for medium-scale projects
- **Higher voltages (400-500 kV)**: Limited but critical for major interconnections

### Data Limitations

1. **Battery Project Locations**: Many projects lack explicit state information in the dataset
2. **Terminal Coverage**: National dataset may not include all terminals, especially newer ones
3. **Victoria-Specific Data**: Additional 65 terminals from AEMO not included in national analysis
4. **Geographic Coordinates**: Available but not used in this high-level analysis

### Recommendations for Further Analysis

#### 1. Geospatial Mapping
- Map all battery projects and terminal stations using coordinates
- Calculate distances between each battery and nearest terminal
- Identify clusters and gaps in infrastructure

#### 2. Capacity-Voltage Correlation
- Analyze if larger battery projects tend to connect to higher voltage terminals
- Identify optimal voltage levels for different battery sizes

#### 3. Grid Connection Analysis
- Identify terminals with available capacity for new connections
- Analyze transmission line capacities near battery projects
- Assess grid congestion and connection opportunities

#### 4. Investment Prioritization
- Prioritize regions with high terminal density but low battery deployment
- Identify terminals needing upgrades for battery integration
- Target areas with renewable energy co-location potential

### Files in This Analysis

1. **`australia_battery_storage_simple_FINAL.csv`** - 278 battery projects
2. **`all_australian_terminals.csv`** - 46 terminal stations (national)
3. **`victoria_terminals_aemo.csv`** - 65 terminal stations (Victoria-specific)
4. **`correlation_summary.json`** - Complete statistical summary
5. **`all_australian_terminals_summary.txt`** - Terminal station details

### Next Steps

1. **Enhanced Location Data**: Improve state/region identification for battery projects
2. **Victoria-Specific Analysis**: Incorporate AEMO's 65 terminals for detailed Victoria analysis
3. **Temporal Analysis**: Track battery and terminal development over time
4. **Economic Analysis**: Assess investment returns based on terminal proximity

### Conclusion

The analysis reveals a growing battery storage sector with significant capacity (62+ GW) and a established terminal infrastructure concentrated in Western Australia. The 132 kV and 330 kV terminals are most common, aligning well with large-scale battery deployment. Further geospatial analysis is needed to optimize battery-terminal connections and identify investment opportunities.

---
*Report generated: April 7, 2026*  
*Data sources: Battery storage projects database, Geoscience Australia substations, AEMO Victoria terminals*