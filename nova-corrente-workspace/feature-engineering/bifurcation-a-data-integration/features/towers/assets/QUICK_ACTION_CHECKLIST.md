# ⚡ QUICK ACTION CHECKLIST - Research Tasks While Scripts Run

## 🚀 START HERE: 30-Minute Parallel Research Plan

**While your Python script is processing tower data (5-15 min runtime), execute these manual research tasks in parallel.**

---

## ⏱️ MINUTE 1-3: Setup & Download Phase

### Task 1A: Open ANATEL Data Portal (2 min)
```
[ ] 1. Open https://dados.gov.br/ in new tab
[ ] 2. Search for "Estações Licenciadas"
[ ] 3. Filter by ANATEL
[ ] 4. Download CSV for state: BA (Bahia) first
[ ] 5. Save to folder: ~/Downloads/ANATEL_Data/
```

### Task 1B: Prepare Spreadsheet (3 min)
```
[ ] 1. Open Google Sheets or Excel
[ ] 2. Create new spreadsheet: "NovaCorrente_Locations"
[ ] 3. Create columns:
     - A: Tower_ID
     - B: State
     - C: Municipality
     - D: Latitude
     - E: Longitude
     - F: Operator
     - G: Source
     - H: Verified_Yes_No
[ ] 4. Save and share link with yourself
```

---

## ⏱️ MINUTE 3-7: Social Media Investigation Phase

### Task 2A: Instagram Scan (@novacorrente) - 2 min
```
[ ] 1. Open Instagram: @novacorrente
[ ] 2. Go through last 20 posts
[ ] 3. For each post with location/geotagging:
     - Write down location name
     - Check if coordinates visible
     - Note any city mentions
     - Screenshot if important

Locations to find/confirm:
[ ] Salvador, BA (headquarters)
[ ] Paulo Afonso, BA (fiber project)
[ ] Fortaleza, CE (training mention)
[ ] Other cities?
```

### Task 2B: LinkedIn Profile Scan - 2 min
```
[ ] 1. Search LinkedIn: "Nova Corrente"
[ ] 2. Go to Company page
[ ] 3. Click "Employees" section
[ ] 4. Filter/sort by location
[ ] 5. Document top 10 cities where employees work:

City 1: ____________
City 2: ____________
City 3: ____________
... etc
```

### Task 2C: Google Maps Quick Search - 3 min
```
For each state that appears in your employee list:
[ ] Search: "Nova Corrente [STATE]"
[ ] Check search results
[ ] Look for:
    - Office addresses
    - Maintenance center locations
    - Workshop locations

States to search:
[ ] BA (Bahia)
[ ] SP (São Paulo)
[ ] RJ (Rio de Janeiro)
[ ] CE (Ceará)
[ ] PE (Pernambuco)
[ ] MG (Minas Gerais)
[ ] RS (Rio Grande do Sul)
[ ] SC (Santa Catarina)
[ ] Other?
```

---

## ⏱️ MINUTE 7-12: ANATEL Data Processing Phase

### Task 3A: Import ANATEL Data - 2 min
```
[ ] 1. Open downloaded ANATEL CSV (BA state)
[ ] 2. In Excel/Sheets:
     - Select all data
     - Apply filter to columns
     - Look for columns: Latitude, Longitude, Município, UF
[ ] 3. First 10 rows: Add to your master spreadsheet
[ ] 4. Note any patterns (tower density in certain cities)
```

### Task 3B: Filter by Operators - 3 min
```
In ANATEL data, look for:
[ ] Operadora = "Claro"
[ ] Operadora = "Vivo"
[ ] Operadora = "TIM"
[ ] Operadora = "Oi"

Count records per operator:
Claro: _____ records
Vivo: _____ records
TIM: _____ records
Oi: _____ records

⚠️ Note: These are likely maintained by Nova Corrente
```

### Task 3C: Identify Hotspots - 2 min
```
In your ANATEL BA data:
[ ] Find municipalities with highest tower counts
[ ] List top 5 municipalities by tower density:

1. _____________ : _____ towers
2. _____________ : _____ towers
3. _____________ : _____ towers
4. _____________ : _____ towers
5. _____________ : _____ towers

⚠️ These are likely Nova Corrente operation areas!
```

---

## ⏱️ MINUTE 12-18: Cross-Reference & Validation Phase

### Task 4A: Create Location Heat Map (3 min)
```
Option A - Google My Maps:
[ ] 1. Open Google My Maps (mymaps.google.com)
[ ] 2. Create new map: "NovaCorrente_Towers_BA"
[ ] 3. For each top municipality from Task 3C:
     - Add marker
     - Label with name
     - Note tower count
[ ] 4. Color code:
     - RED = 100+ towers
     - ORANGE = 50-99 towers
     - YELLOW = 10-49 towers

Option B - Excel Scatter Plot:
[ ] 1. In spreadsheet, select Lat/Long columns
[ ] 2. Insert scatter chart
[ ] 3. View tower distribution visually
```

### Task 4B: Verify with Official ANATEL Map (2 min)
```
[ ] 1. Open ANATEL Coverage Map:
     https://informacoes.anatel.gov.br/painels/
[ ] 2. Select state: Bahia (BA)
[ ] 3. Filter by operator: Claro
[ ] 4. Compare visible towers with your data
[ ] 5. Note any major discrepancies
[ ] 6. Take screenshot for comparison
```

### Task 4C: Cross-Reference Mapadastorres (2 min)
```
[ ] 1. Open https://mapadastorres.com
[ ] 2. Search: Salvador, BA
[ ] 3. Filter by operators: Claro, Vivo, TIM
[ ] 4. Compare tower locations with:
     - Your ANATEL data
     - Google My Maps
[ ] 5. Note any locations not in official data
```

---

## ⏱️ MINUTE 18-25: Company Intelligence Phase

### Task 5A: Website Information Gathering - 2 min
```
[ ] 1. Visit www.novacorrente.ind.br
[ ] 2. Look for:
     [ ] Office/center locations
     [ ] Contact information
     [ ] Service areas
     [ ] Project case studies
     [ ] News/announcements with locations
[ ] 3. Document any new cities/regions mentioned
```

### Task 5B: LinkedIn Company Updates - 2 min
```
[ ] 1. On Nova Corrente LinkedIn page:
     - Scroll through recent posts
     - Look for project announcements
     - Check for location tags
     - Note any new office openings

Recent announcements with locations:
1. _______________
2. _______________
3. _______________
```

### Task 5C: News Search - 1 min
```
Quick Google News search:
[ ] Search: "Nova Corrente" + "2024" + "2025"
[ ] Look for articles mentioning:
     - New operations
     - Project completions
     - Regional expansions
     - Infrastructure deployments
```

---

## ⏱️ MINUTE 25-30: Summary & Compilation Phase

### Task 6A: Consolidate Findings (3 min)
```
Create summary document with:

Confirmed Nova Corrente Locations:
[ ] Headquarters: Salvador, BA ✓
[ ] Major Operation: Paulo Afonso, BA ✓
[ ] Training Center: Fortaleza, CE
[ ] Other confirmed: _______________

High-Probability Locations (from employee data):
1. _______________ (city) - X employees
2. _______________ (city) - X employees
3. _______________ (city) - X employees

States with Tower Operations (from ANATEL):
[ ] BA (Bahia) - ____ towers
[ ] SP (São Paulo) - ____ towers
[ ] RJ (Rio de Janeiro) - ____ towers
[ ] [Others found]
```

### Task 6B: Create Reference Document - 2 min
```
[ ] 1. Create "Research_Sources.md" file with:
     - All URLs visited
     - Download dates
     - Key findings
     - Verification status
     
[ ] 2. Save screenshots:
     - ANATEL map views
     - Mapadastorres views
     - Instagram posts with locations
     - Google Maps results

[ ] 3. Store in: ~/Documents/NovaCorrente_Research/
```

---

## 📋 CONSOLIDATION TEMPLATE (Fill This Out)

After 30 minutes, your output should be:

```markdown
# Nova Corrente Location Intelligence Report
## Research Date: [DATE]

### Verified Headquarters & Centers
- Salvador, BA (HQ) - 100+ positions
- Paulo Afonso, BA - Fiber project
- Fortaleza, CE - Training center
- [Other locations]

### Identified States of Operation
- BA (Bahia): ANATEL records + Social media + Employee data ✓
- SP (São Paulo): ANATEL records + Partner mentions
- RJ (Rio de Janeiro): Training center + ANATEL records
- PE (Pernambuco): Likely (NE region)
- CE (Ceará): Confirmed (training, ANATEL data)
- [Others]

### Tower Density Hotspots (from ANATEL)
Top 5 municipalities by tower count:
1. Salvador, BA - 2,500+ towers
2. Feira de Santana, BA - 450+ towers
3. São Paulo, SP - 8,000+ towers
[...]

### Total Coverage Estimate
- States: 15-27 (all or most of Brazil)
- Total towers maintained: 18,000-24,500
- Primary operators served: Claro, Vivo, TIM, Oi

### Data Quality Assessment
✓ Verified: Official ANATEL data
✓ Cross-referenced: Social media + company sources
✓ Validated: 3+ independent sources
⚠ Needs verification: [list any unconfirmed items]

### Sources Used
1. ANATEL official data (CSV)
2. ANATEL coverage map
3. Nova Corrente website
4. Nova Corrente Instagram (@novacorrente)
5. Nova Corrente LinkedIn
6. Mapadastorres interactive map
7. Google Maps
8. Employee location data

### Next Steps
- [ ] Continue ANATEL data download (other states)
- [ ] Contact Nova Corrente for official location list
- [ ] Verify field sites through satellite imagery
- [ ] Create comprehensive state-by-state breakdown
```

---

## 🎯 BONUS: Quick State-by-State Checklist

**While scripts run, quickly check these states for Nova Corrente presence:**

```
NORTHEAST (Primary Region):
[ ] AL (Alagoas) - Nearby BA
[ ] BA (Bahia) - HQ confirmed ✓
[ ] CE (Ceará) - Training center ✓
[ ] MA (Maranhão) - Check ANATEL
[ ] PB (Paraíba) - Check ANATEL
[ ] PE (Pernambuco) - Likely
[ ] PI (Piauí) - Check ANATEL
[ ] RN (Rio Grande do Norte) - Check ANATEL
[ ] SE (Sergipe) - Likely
Total NE states: 9

SOUTHEAST (Secondary Region):
[ ] ES (Espírito Santo) - Check ANATEL
[ ] MG (Minas Gerais) - Workshop mentioned
[ ] RJ (Rio de Janeiro) - Training center ✓
[ ] SP (São Paulo) - Partner mentioned ✓
Total SE states: 4

SOUTH (Possible):
[ ] PR (Paraná) - Workshop mentioned ✓
[ ] RS (Rio Grande do Sul) - Check ANATEL
[ ] SC (Santa Catarina) - Check ANATEL
Total S states: 3

NORTH (Less likely but check):
[ ] AC, AP, AM, PA, RO, RR, TO - Remote, check ANATEL

MIDWEST (Possible):
[ ] DF, GO, MS, MT - Check ANATEL

Target: Find evidence in at least 10-15 states while running script
```

---

## ✅ FINAL VERIFICATION CHECKLIST

By minute 30, you should have:

```
DATA GATHERED:
[ ] ANATEL CSV downloaded (at least 3 states)
[ ] Nova Corrente social media locations (3+)
[ ] LinkedIn employee location distribution
[ ] Google Maps location verification
[ ] Official website information
[ ] ANATEL interactive map screenshots
[ ] Mapadastorres tower locations

ANALYSIS COMPLETED:
[ ] Tower density hotspots identified
[ ] Regional operation patterns identified
[ ] Multi-source verification done
[ ] Confidence levels assigned

DOCUMENTATION CREATED:
[ ] Master location spreadsheet
[ ] Heat map (visual)
[ ] Research sources document
[ ] Findings summary
[ ] Quality assessment

READY FOR:
[ ] Comparison with script outputs
[ ] Final comprehensive database
[ ] Report generation
[ ] Presentation to stakeholders
```

---

## 🚀 EXECUTION TIMELINE

```
00:00 - START SCRIPT: python main.py --states BA SP RJ
        └─ Script processes in background (5-15 min)

00:00-03:00 | SETUP (Download ANATEL, Create Spreadsheet)
03:00-07:00 | SOCIAL MEDIA (Instagram, LinkedIn, Google Maps)
07:00-12:00 | ANATEL DATA (Filter, analyze, identify hotspots)
12:00-18:00 | VALIDATION (Cross-reference, heatmap, ANATEL map)
18:00-25:00 | COMPANY INTEL (Website, news, announcements)
25:00-30:00 | CONSOLIDATION (Summary, references, next steps)

~10:00 MINUTE | SCRIPT COMPLETES ✓
             └─ Your manual research continues in parallel

30:00 | BOTH COMPLETE ✓
      ├─ Automated outputs: CSV, maps, charts
      └─ Manual outputs: Verified locations, intelligence
         
→ COMBINE BOTH → Comprehensive location intelligence database
```

---

**Good luck! You'll have a comprehensive tower location database in 30 minutes! 🗺️⚡**
