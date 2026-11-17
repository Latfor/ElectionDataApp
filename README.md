# NY Election Districts — Interactive Results Map

An interactive, precinct-level election results viewer for New York State covering general elections from 2020 through 2025. Users pick an election year, a race, and a field to shade (total votes, Democratic, Republican, Conservative, etc.), and the map colors each election district accordingly. Hovering over a district shows the full vote breakdown in the legend.

## Features

- **Precinct-level choropleth map** — shaded by any vote field (total, dem, rep, con, rtl, lib, ind, oth, blank)
- **Year selector** — 2020–2025 general elections
- **Race selector** — all races on the ballot for the chosen year
- **Overlay layers** — Assembly, State Senate, Congressional districts, NYC neighborhoods, and county boundaries
- **Hover tooltip** — shows the district's full vote table with percentages
- **Built with [Leaflet](https://leafletjs.com/)** — no external map tile dependencies required at runtime

## Project Structure

```
ElectionDataApp/
├── index.html              # Single-page web app (Leaflet + vanilla JS)
├── build_data.py           # Data pipeline: shapefiles + CSV → GeoJSON/JSON
├── start-server.ps1        # Local static file server (PowerShell)
├── data/                   # Generated output (created by build_data.py)
│   ├── ed{yy}.geojson      # Election district polygons per year (WGS84)
│   ├── county.geojson      # County outlines
│   ├── assembly.geojson    # NY Assembly districts
│   ├── senate.geojson      # NY State Senate districts
│   ├── congress.geojson    # US Congressional districts (NY)
│   ├── neighborhoods.geojson  # NYC neighborhoods (NTA 2020)
│   ├── votes{yy}.json      # Vote tallies per race and election district
│   └── meta.json           # Years, races, county names, field list
├── vendor/leaflet/         # Bundled Leaflet library (offline-capable)
├── elecdata20-25.csv       # Election results source data
├── Race_codes.csv          # Race ID → race name lookup
├── ed{yy}.shp / .dbf / …  # Election district shapefiles (2020–2025)
├── cb_2024_36_sldl_500k.*  # Census Assembly district boundaries
├── cb_2024_36_sldu_500k.*  # Census State Senate boundaries
├── cb_2024_us_cd119_500k.* # Census Congressional district boundaries
├── county.*                # County shapefile
└── nynta2020.*             # NYC Neighborhood Tabulation Areas shapefile
```

## Requirements

- Python 3.8+ with **numpy** and **pandas**
- PowerShell (for the local server script)

Install dependencies:
```
pip install numpy pandas
```

## Usage

### 1. Build the data files

Run once (or whenever source data changes) to generate everything in `data/`:

```
python build_data.py
```

Optional flags:
- `--districts` — rebuild only the legislative district layers
- `--extras` — rebuild only county and neighborhood layers

### 2. Start the local server

```
powershell -ExecutionPolicy Bypass -File start-server.ps1
```

Then open **http://localhost:8000/** in your browser. Use `-Port 8080` if port 8000 is already in use.

### 3. Use the map

1. Select an **election year** from the dropdown.
2. Select a **race** (e.g., Governor, US Senator, Assembly Member).
3. Click a **field** to shade the map (Total, Dem, Rep, Con, etc.).
4. Toggle overlay layers (counties, Assembly, Senate, Congress, neighborhoods) using the checkboxes.
5. Hover over any election district to see the full vote breakdown.

## Data Sources

- Election results: New York State Board of Elections
- Election district shapefiles: NYS GIS / Board of Elections
- Legislative district boundaries: [US Census Bureau TIGER/Line 2024](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html)
- NYC neighborhoods: [NYC Department of City Planning NTA 2020](https://www.nyc.gov/site/planning/data-maps/open-data.page)

## License

Data from the US Census Bureau and NYC DCP is public domain. See individual source agency terms for election results data.
