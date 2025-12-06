# 🔍 MANUAL RESEARCH GUIDE - Finding All NovaCorrente Tower Locations & Telecom Infrastructure

## While Your Scripts Run - Comprehensive Location Intelligence Gathering

This guide helps you manually discover and validate tower locations, operations centers, and related telecom infrastructure across Brazil while the automated scripts process data.

---

## 📍 PART 1: DIRECT COMPANY RESEARCH (Nova Corrente)

### 1.1 Official Nova Corrente Information

**Headquarters Location**
```
Nova Corrente
Rua Frederico Simões, 1513
Salvador, Bahia 41820-774
Brazil

Phone: Contact via website
Website: www.novacorrente.ind.br
LinkedIn: linkedin.com/company/nova-corrente
Instagram: @novacorrente
Facebook: Nova Corrente Official Page
```

**Key Stats (as of 2024-2025)**
- **+24,500 torres** under maintenance
- **+100 operational positions** at headquarters (Salvador-BA)
- **Target: 150+ positions by 2026**
- **Founded**: 2002 (25+ years of operation)
- **Employees**: 201-500 people

---

### 1.2 Regional Operation Centers (Research These)

**Primary Region: Northeast**
- Headquarters: Salvador, Bahia
- Key states: BA (Bahia), PE (Pernambuco), CE (Ceará)
- Known projects: Fiber optic infrastructure (Paulo Afonso/BA)

**Secondary Centers (by evidence)**
- **Belo Horizonte**: Workshop location (2024)
- **Rio de Janeiro**: Training center mentioned
- **Curitiba**: Workshop location
- **Fortaleza**: Workshop location
- **São Paulo**: Partner offices listed

**To Find Regional Offices Manually:**
1. Check LinkedIn employee profiles (filter by location)
2. Search "Nova Corrente [STATE]" on Google Maps
3. Contact HR through website for operational centers list
4. Check "Qualidade nas Alturas" project (2024) locations

---

### 1.3 Company Social Media Intelligence

**Instagram Research** (@novacorrente)
Look for:
- Posts showing equipment installations
- Geotag information in posts
- "Behind the scenes" from operations
- Project announcements with location names
- Team photos showing office locations

**Examples Found:**
- Salvador-BA: Headquarters with 100+ positions
- Paulo Afonso/BA: 6 km fiber optic project (Rio São Francisco)
- Location-tagged maintenance projects
- Regional workshops (Belo Horizonte, Rio, Curitiba, Fortaleza)

**LinkedIn Research**
Search for:
- Employees filtering by "Nova Corrente"
- Job postings showing location requirements
- Company updates with new office/center announcements
- Project highlights with geographic details

---

## 📊 PART 2: ANATEL OFFICIAL DATA (Free Public Access)

### 2.1 ANATEL Open Data Portal

**Portal URL**
```
https://dados.gov.br/
Portal: Agência Nacional de Telecomunicações (Anatel)
Data Format: CSV, GeoJSON, Parquet, JSON
```

**Available Datasets**

1. **Estações Licenciadas (Licensed Stations)**
   - ERB (Estação Rádio Base) - Radio Base Stations
   - All cell towers licensed in Brazil
   - Format: CSV with coordinates
   - Fields: Latitude, Longitude, Municipality, State, Operator

2. **Cobertura Móvel (Mobile Coverage)**
   - Signal coverage maps (3G, 4G, 5G)
   - Interactive maps by municipality
   - Available at: https://informacoes.anatel.gov.br/painels/infraestrutura/panorama

3. **Serviços de Telecomunicação**
   - Service licenses by operator
   - Infrastructure data by region

**How to Access Manually:**

Step 1: Visit https://dados.gov.br/
```
Search: "Estações Licenciadas"
Filter: ANATEL
Format: CSV or GeoJSON
```

Step 2: Download state-by-state data
```
For each state (AC, AL, AP... TO):
- Download CSV
- Import to Excel/Google Sheets
- Filter by "Nova Corrente" or relevant operators
```

Step 3: Use Coordinate Columns
```
Columns to extract:
- Número da Estação (Station Number)
- Latitude / Longitude (coordinates)
- UF (State code)
- Município (Municipality)
- Bairro (Neighborhood)
- Operadora (Operator)
- Frequência (Frequency)
```

---

### 2.2 ANATEL Mosaico System (More Detailed)

**Access URL**
```
https://sistemas.anatel.gov.br/se/public/view/b/licenciamento.php
System: ANATEL Mosaico (Sistema Integrado de Gestão e Controle do Espectro)
```

**What You Can Query:**
- Licensed radio base stations (ERB) in any location
- Specific frequencies and operators
- Installation dates and technical specs
- Signal coverage details

**Manual Search Steps:**
1. Navigate to ANATEL Mosaico portal
2. Select "Consulta de Estações" (Station Query)
3. Filter by:
   - State (UF)
   - Municipality
   - Service type (SMP - Serviço Móvel Pessoal = mobile)
   - Operator (Claro, Vivo, TIM, Oi)
4. Export results to CSV
5. Analyze geographic patterns

---

## 🗺️ PART 3: INTERACTIVE MAPPING TOOLS

### 3.1 ANATEL Coverage Maps

**Official Interactive Map**
```
URL: https://informacoes.anatel.gov.br/painels/infraestrutura/panorama
Features:
- 3G coverage by operator
- 4G coverage by operator
- 5G (when available)
- Municipality-level breakdown
- Urban vs rural coverage
```

**Manual Research:**
1. Open the map
2. Search municipality names related to Nova Corrente operations
3. Zoom to view individual tower locations
4. Take screenshots of tower density
5. Correlate with your data

### 3.2 Mapadastorres.com (3rd Party)

**URL**: https://mapadastorres.com

**Features:**
- Crowd-sourced tower locations
- Operator filtering (Claro, Vivo, TIM, Brisanet)
- Interactive map interface
- Zoom to street level
- User comments with tower info

**Manual Research:**
1. Filter by state
2. Search municipalities known to have Nova Corrente operations
3. Document tower clusters
4. Compare with your scraped data for validation

### 3.3 Google Maps Investigation

**Search Strategies:**

**Direct Location Search:**
```
"Nova Corrente" + [city name]
"Nova Corrente" + torres
"Nova Corrente" + manutenção
[City name] + "torre de celular"
[City name] + "site 4G"
```

**Business Location Research:**
1. Search "Nova Corrente Salvador BA"
2. Check "Nearby" businesses and locations
3. Look for equipment supplier partners
4. Check related infrastructure companies

---

## 🏢 PART 4: IDENTIFYING INFRASTRUCTURE TYPES

### 4.1 Tower Installation Types (What to Look For)

**1. Metallic Towers (Torres Metálicas)**
- Height: 20-80 meters
- Visible from distance
- Multiple antennas mounted
- Guy-wire cables
- Usually near roads/highways

**Search locations:** 
- Urban: City centers, malls, offices
- Rural: Highways, mountains, open fields

**2. Underground Stations (Estações Subterrâneas)**
- Below-ground installations
- Subtle surface markers
- Usually near building basements
- Protected from weather

**Search locations:**
- Basements of commercial buildings
- Underground parking facilities
- Utility tunnels

**3. Poles (Postes de Telecomunicação)**
- 15-40 meters
- Often near roads
- Shared with electrical poles
- Single antenna or small arrays

**Search locations:**
- Residential streets
- Highway poles
- Urban/suburban areas

**4. Rooftop Installations**
- On building rooftops
- Smaller antennas
- Less visible
- Common in cities

**Search locations:**
- Shopping centers
- Office buildings
- Hospitals
- Schools

---

### 4.2 Infrastructure Documentation

**Key Information to Document (For Each Location):**

```
Location Data:
├─ Coordinates (Lat/Long)
├─ Address (Street, Number, City, State)
├─ Installation Type (Tower/Pole/Rooftop/Underground)
├─ Height (meters)
├─ Operator (Claro/Vivo/TIM/Oi)
├─ Maintenance Company (Nova Corrente?)
│
Technical Data:
├─ Frequencies (MHz)
├─ Technology (3G/4G/5G)
├─ Antennas Count
├─ Last Service Date
├─ Service Type (Preventive/Corrective)
│
Access & Safety:
├─ Access road type (paved/unpaved)
├─ Security fence (yes/no)
├─ Climbing difficulty
├─ Maintenance frequency

Geographic Context:
├─ Nearest town/city
├─ Distance from main highway
├─ Population served
├─ Urban/Rural classification
├─ Coverage area (km radius)
```

---

## 🔎 PART 5: STATE-BY-STATE RESEARCH CHECKLIST

### 5.1 Priority States (Known Nova Corrente Operations)

**State: Bahia (BA) - HIGHEST PRIORITY**
```
Known locations:
├─ Salvador (headquarters, 100+ positions)
├─ Paulo Afonso (fiber project)
├─ Feira de Santana
├─ Ilhéus
├─ Vitória da Conquista

Research steps:
1. Check ANATEL data for BA
2. Search Google Maps "Torres BA Claro/Vivo/TIM"
3. Look for maintenance service ads
4. Check municipal permits
5. Contact local telecom companies
```

**State: Pernambuco (PE)**
```
Likely locations:
├─ Recife (capital, likely major center)
├─ Olinda
├─ Caruaru
├─ Cabo de Santo Agostinho

Research:
1. ANATEL PE query
2. LinkedIn employees in PE
3. "Nova Corrente Pernambuco" search
```

**State: Ceará (CE)**
```
Likely locations:
├─ Fortaleza (training center mentioned)
├─ Caucaia
├─ Maracanaú
├─ Sobral

Research:
1. ANATEL CE dataset
2. Instagram/Facebook posts from Fortaleza
3. Workshop location details
```

**State: São Paulo (SP)**
```
Likely locations:
├─ São Paulo (capital)
├─ Campinas
├─ Santos
├─ Interior cities

Research:
1. ANATEL SP massive dataset
2. Partner companies in SP
3. LinkedIn contacts in SP
```

**State: Rio de Janeiro (RJ)**
```
Likely locations:
├─ Rio de Janeiro (capital, major training center)
├─ Niterói
├─ Duque de Caxias

Research:
1. ANATEL RJ
2. Training workshop locations
3. Operator regional offices
```

### 5.2 All 27 States Research Template

For EACH state (AC, AL, AP, AM, BA, CE, DF, ES, GO, MA, MT, MS, MG, PA, PB, PR, PE, PI, RJ, RN, RS, RO, RR, SC, SP, SE, TO):

```bash
# Create a spreadsheet with columns:
State_Code | State_Name | Region | ANATEL_Records | Known_Centers | Notes

# Fill in:
BA | Bahia | Northeast | [download ANATEL data] | Salvador, Paulo Afonso | HQ location
SP | São Paulo | Southeast | [download] | São Paulo, Campinas | Major market
RJ | Rio de Janeiro | Southeast | [download] | Rio de Janeiro | Training center
...
```

---

## 📋 PART 6: MANUAL DATA COLLECTION FORMS

### 6.1 Tower Location Documentation Form

```
LOCATION IDENTIFICATION
Tower ID: ________________
Date Found: ________________
Source: [ANATEL/Google/Instagram/Other]

GEOGRAPHIC DATA
Address: _________________________
Municipality: ________ State: ________
Latitude: _____________ Longitude: _____________
Elevation: _________ meters
Map Reference: _________________________

INFRASTRUCTURE DETAILS
Tower Type: [Metallic/Pole/Rooftop/Underground]
Height: _________ meters
Installation Year: _________
Current Operators: [check all]
  ☐ Claro    ☐ Vivo    ☐ TIM    ☐ Oi    ☐ Other: _______

TECHNICAL SPECIFICATIONS
Technology: [3G/4G/5G] _________
Frequencies: ____________ MHz
Number of Antennas: _______
Power Rating: _______ Watts

MAINTENANCE INFORMATION
Maintenance Provider: [Nova Corrente/Other]
Last Maintenance: ___/___/___
Service Type: [Preventive/Corrective]
Maintenance Frequency: ____________

VERIFICATION
Verified by: [ANATEL/Visual/Contact]
Photo/Screenshot: ☐ Yes ☐ No
Comments: _________________________________
```

---

## 🌐 PART 7: ONLINE RESEARCH SOURCES (Portuguese-Language)

### 7.1 Government & Regulatory Sources

**ANATEL - Agência Nacional de Telecomunicações**
```
Main Portal: https://www.gov.br/anatel/
Open Data: https://dados.gov.br/
Coverage Maps: https://informacoes.anatel.gov.br/painels/
Regulations: https://www.anatel.gov.br/consumidor
```

**Telebrasil - Associação Brasileira de Telecomunicações**
```
Website: https://www.telebrasil.org.br/
Resources: Industry reports, infrastructure data
News: Latest telecom developments
```

**IBGE - Instituto Brasileiro de Geografia e Estatística**
```
Geographic Data: https://www.ibge.gov.br/
Municipal Information: Complete municipality database
Population/Regional Data: For coverage analysis
```

### 7.2 News & Industry Sources

**Telecom News Portals (PT-BR)**
```
TeleSíntese: https://telesintese.com.br/
  - Infrastructure news
  - Tower updates
  - Operator announcements

TeleTime: https://teletime.com.br/
  - Industry analysis
  - Regional coverage reports
  - Maintenance services

Teleco: https://www.teleco.com.br/
  - Technical information
  - Tower locations data
  - Operator comparison
```

**Search Terms (Portuguese):**
```
"torres de celular" + [estado]
"manutenção de torres" + [cidade]
"estação rádio base"
"infraestrutura de telecomunicação"
"cobertura móvel"
"operadora claro/vivo/tim"
"antena de celular"
```

### 7.3 Local Research Sources

**Municipal Level:**
```
City halls (Prefeituras): Often have records of tower permits
  Search: [City name] + "torre de telecomunicação" + licença
  
Regional Development Agencies:
  Search: [State] + "agência de desenvolvimento" + infraestrutura

Chamber of Commerce (Câmaras de Comércio):
  May have business listings for tower maintenance companies
```

---

## 📊 PART 8: DATA CORRELATION WORKFLOWS

### 8.1 Cross-Referencing Found Data

**While your scripts run, manually correlate:**

```
Step 1: Compile Multiple Sources
├─ ANATEL dataset (official)
├─ Google Maps findings
├─ Instagram posts (locations)
├─ LinkedIn employee locations
└─ News mentions

Step 2: Create Master List
├─ Column A: Tower ID (from ANATEL)
├─ Column B: Coordinates
├─ Column C: Municipality
├─ Column D: Operator
├─ Column E: Maintenance Provider (if found)
├─ Column F: Data Source
├─ Column G: Verification Status

Step 3: Identify Gaps
├─ Missing coordinates
├─ No maintenance provider
├─ Unverified locations
├─ Conflicting information

Step 4: Fill Gaps
├─ Use Google Maps to pinpoint exact locations
├─ Contact companies for verification
├─ Cross-reference ANATEL data
├─ Check news archives
```

### 8.2 Creating Heat Maps (Manual Version)

**Tools:**
- Google My Maps
- Bing Maps
- QGIS (free GIS software)

**Process:**
```
1. Take your compiled data (coordinates)
2. Plot on Google My Maps:
   - Color code by state
   - Size markers by tower density
   - Add labels with tower IDs
3. Create layers for:
   - Maintenance providers
   - Operators
   - Technology (3G/4G/5G)
4. Export as KML or GeoJSON
```

---

## 🎯 PART 9: VALIDATION CHECKLIST

As you gather information, validate using:

### 9.1 Verification Sources

```
☐ ANATEL official data (most reliable)
☐ Google Maps verification (visual)
☐ Operator websites (Claro/Vivo/TIM coverage)
☐ Recent news (last 12 months)
☐ Local business listings
☐ Company social media confirmation
☐ Employee testimony (LinkedIn)
☐ Municipal permits/records
```

### 9.2 Data Quality Flags

```
GREEN FLAGS:
☑ Found in ANATEL official data
☑ Visible on Google Maps
☑ Confirmed by operator website
☑ Recent maintenance records
☑ Multiple independent sources

RED FLAGS:
✗ No ANATEL record
✗ Cannot locate on Google Maps
✗ Conflicting information
✗ Outdated data (>2 years)
✗ Single source only

ORANGE FLAGS:
⚠ Limited information available
⚠ Likely but unconfirmed
⚠ Local knowledge required
⚠ Needs on-site verification
```

---

## 📈 PART 10: ORGANIZING YOUR FINDINGS

### 10.1 Spreadsheet Structure (While Scripts Run)

**Master Location Database**
```
Spreadsheet columns:
1. Tower_ID (unique identifier)
2. State_Code (AC, BA, SP, etc.)
3. State_Name
4. Region (North, Northeast, etc.)
5. Municipality
6. Neighborhood
7. Address
8. Latitude (decimal)
9. Longitude (decimal)
10. Installation_Type (Tower/Pole/Rooftop)
11. Height_Meters
12. Operator_Primary
13. Operator_Secondary
14. Technology (3G/4G/5G)
15. Frequencies
16. Nova_Corrente_Maintained (Y/N)
17. Last_Service_Date
18. Service_Type
19. Access_Type (paved/unpaved)
20. Data_Source (ANATEL/Google/News)
21. Verification_Status
22. Notes
23. Photo_URL
```

### 10.2 Tagging System

```
#PRIORITY_HIGH: Major metropolitan areas
#PRIORITY_MEDIUM: Regional centers
#PRIORITY_LOW: Rural areas

#VERIFIED: Confirmed from multiple sources
#UNVERIFIED: Single source only
#NEEDS_REVIEW: Conflicting information

#ACTIVE: Currently operational
#PLANNED: Under construction
#DECOMMISSIONED: No longer in service

#MAINTENANCE: Needs service
#HEALTHY: Recently maintained
#UNKNOWN: No service history
```

---

## 🚀 PART 11: PARALLEL RESEARCH WHILE SCRIPTS RUN

**Time Allocation (While Python processes):**

```
Script Runtime: ~5-15 minutes (Full Brazil) or ~2-5 minutes (Specific States)

PARALLEL MANUAL TASKS:

Task 1 (Mins 1-3): Download ANATEL Data
├─ Visit dados.gov.br
├─ Filter for "Estações Licenciadas"
├─ Download top 5 states as CSV

Task 2 (Mins 3-7): Create Master Spreadsheet
├─ Open Google Sheets
├─ Create columns from Section 10.1
├─ Start populating known locations

Task 3 (Mins 7-10): Google Maps Investigation
├─ Search "Nova Corrente Salvador"
├─ Document locations
├─ Take screenshots

Task 4 (Mins 10-15): Social Media Intelligence
├─ Check Instagram @novacorrente
├─ Look for geotags
├─ Document any new locations
├─ Note employee locations (LinkedIn)

Task 5 (Ongoing): Reference Compilation
├─ Document all sources found
├─ Create bibliography
├─ Keep URLs organized
```

---

## 📞 PART 12: DIRECT CONTACT RESEARCH

### 12.1 Companies to Contact

**Primary:**
```
Nova Corrente
- Email: [find on website]
- Phone: [find on website]
- Contact form: www.novacorrente.ind.br
- LinkedIn DM: linkedin.com/company/nova-corrente

Request Information:
1. "Locations of all maintenance centers by state"
2. "List of municipalities where you operate"
3. "Partnership with our project [explain]"
```

**Secondary - Major Operators:**
```
Claro
- Infrastructure department
- Coverage/deployment info

Vivo/Telefonica
- Tower locations
- Maintenance contracts

TIM
- Infrastructure data
- Regional information
```

### 12.2 Public Information Requests (LGPD-Compliant)

```
Government Agencies:
1. ANATEL - "Lei de Acesso à Informação" (Information Access Law)
   - Request: Complete tower database by state
   - Expected response: 30 days

2. IBGE - Geographic/demographic data
   - Request: Municipality boundaries + population

3. State Governments - Infrastructure records
   - Request: Tower permits by municipality
```

---

## 📚 SUMMARY: YOUR RESEARCH WORKFLOW

```
┌─────────────────────────────────────┐
│   START AUTOMATED SCRIPT            │
│   (python main.py --states SP BA)   │
└──────────────┬──────────────────────┘
               │
               ├─────────────────────────────┬──────────────────┐
               │                             │                  │
         (While Script Runs)          (Parallel Activity)    (Continue)
               │                             │                  │
               ▼                             ▼                  ▼
         ┌──────────────┐         ┌─────────────────────┐   │
         │ Processing  │         │ Manual Research:   │   │
         │ Tower Data  │         │ 1. Download ANATEL  │   │
         │ from ANATEL │         │ 2. Google Maps      │   │
         │ + Sources   │         │ 3. Social Media     │   │
         │ + Organize  │         │ 4. Create Master DB │   │
         │ by State    │         │ 5. Correlate Data   │   │
         │ + Region    │         └─────────────────────┘   │
         └──────────────┘                                   │
               │                                             │
               ▼                                             ▼
         ┌──────────────┐                           ┌──────────────┐
         │ Script       │                           │ Manual       │
         │ Outputs:     │                           │ Outputs:     │
         │ - CSV files  │                           │ - Verified   │
         │ - Maps       │                           │   locations  │
         │ - Charts     │                           │ - Contact    │
         │ - Reports    │                           │   info       │
         └──────────────┘                           │ - Heat maps  │
               │                                     │ - Source DB  │
               └─────────────────┬───────────────────┘              │
                                 │                                  │
                                 ▼                                  │
                         ┌──────────────────┐                      │
                         │ COMBINE RESULTS  │                      │
                         │ Cross-reference  │                      │
                         │ Validate         │                      │
                         │ Create Final     │                      │
                         │ Comprehensive    │                      │
                         │ Database         │                      │
                         └──────────────────┘                      │
```

---

## 🎯 FINAL CHECKLIST FOR COMPLETE COVERAGE

As you conduct this parallel manual research:

```
COMPANY INTELLIGENCE:
☐ Nova Corrente headquarters verified
☐ All regional operation centers identified
☐ Employee count by location documented
☐ Social media locations compiled
☐ LinkedIn geographic distribution mapped

REGULATORY DATA:
☐ ANATEL full dataset downloaded (all states)
☐ Municipality-level tower counts calculated
☐ Operator distribution analyzed
☐ Technology deployment (3G/4G/5G) mapped
☐ License information compiled

INFRASTRUCTURE MAPPING:
☐ All 5 regions have location data
☐ All 27 states researched
☐ Primary cities in each state identified
☐ Tower types documented
☐ Maintenance frequency patterns noted

VALIDATION COMPLETED:
☐ Sources cross-referenced
☐ Gaps identified
☐ Conflicts resolved
☐ Quality assessment done
☐ Verification status assigned

DOCUMENTATION:
☐ Master database created
☐ Heat maps generated
☐ Reports compiled
☐ Contact information organized
☐ Future research needs identified
```

---

## 🔗 QUICK REFERENCE LINKS

```
PORTUGUESE-LANGUAGE SOURCES:
- ANATEL Portal: https://www.gov.br/anatel/
- Dados Abertos: https://dados.gov.br/
- Mosaico System: https://sistemas.anatel.gov.br/
- TeleSíntese News: https://telesintese.com.br/
- TeleTime News: https://teletime.com.br/

NOVA CORRENTE:
- Website: https://www.novacorrente.ind.br/
- LinkedIn: https://linkedin.com/company/nova-corrente
- Instagram: https://instagram.com/novacorrente/
- Facebook: Nova Corrente Official

INTERACTIVE TOOLS:
- ANATEL Coverage Map: https://informacoes.anatel.gov.br/painels/
- Mapadastorres: https://mapadastorres.com
- Google Maps: https://maps.google.com

GEOGRAPHIC DATA:
- IBGE: https://www.ibge.gov.br/
- Telebrasil: https://www.telebrasil.org.br/
```

---

**This manual research complements your automated scripts perfectly!**

While your Python pipeline processes and organizes official data, your manual investigation provides:
- Context and verification
- Human intelligence
- Contact information
- Local knowledge
- Quality assurance
- Comprehensive coverage

**Time to complete:** 2-4 hours of research = Comprehensive location database ✅

Good luck with your tower location discovery! 🗺️📍🔍
