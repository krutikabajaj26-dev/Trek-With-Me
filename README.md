# Sahyadri Fort Atlas

## Project Report

### 1. Project overview

Sahyadri Fort Atlas is a local desktop guide to forts in Maharashtra. It brings fort photographs, short historical notes, visitor information, and map links together in one Python application. The interface is built with Tkinter and reads its catalogue and photographs from files included with the project.

The current catalogue contains eight forts: Lohagad, Raigad, Rajgad, Sinhagad, Sindhudurg, Pratapgad, Shivneri, and Panhala.

### 2. Aim and objectives

- Make information about the listed forts easy to browse from a desktop app.
- Let visitors search and filter forts by name, district, and fort type.
- Show a photograph and a compact visitor snapshot for the selected fort.
- Present history, highlights, approach information, suggested visit time, and safety notes together.
- Provide a distance estimate from a chosen starting location and a link to Google Maps.

### 3. Main application features

| Feature | What it does |
| --- | --- |
| Fort collection | Displays the local fort list and lets users select a fort. |
| Search and filters | Searches fort names, Marathi names, districts, and taglines; filters by hill or sea fort and by district. |
| Fort snapshot | Shows the selected fort's local photograph, Marathi name, district, type, elevation, visit time, and safety note. |
| History and highlights | Opens an in-app guide with history, timeline entries, places to explore, approach information, and safety notes. |
| Intro and dashboard motion | Shows a short, full-screen introduction followed by animated side panels. |
| Distance from my location | Looks up an approximate location using an internet location service and calculates straight-line distance to the selected fort. |
| Manual starting point | Allows latitude and longitude to be entered when online location lookup is unavailable or a more precise starting point is preferred. |
| Maps | Opens the selected fort in Google Maps; when a starting location is available, it opens a directions link. |
| Touchpad scrolling | Supports mouse-wheel and touchpad scrolling on the history and highlights page. |

### 4. User interface and colour palette

The dashboard uses a dark, reflective heritage look. The history page uses lighter cream and sand surfaces for reading longer text.

| UI role | Colour | Hex value |
| --- | --- | --- |
| Main dashboard background | Deep ink green | `#17201B` |
| Side panels | Dark forest charcoal | `#27312B` |
| Panel controls | Muted green | `#354139` |
| Main light text | Warm white | `#F9F7F1` |
| Secondary text | Soft sage grey | `#C8CDC4` |
| Main highlight | Heritage gold | `#D5B83E` |
| Reading-page background | Cream | `#F7F1E5` |
| Reading-page cards | Sand beige | `#E7D6B5` |
| Heritage accent | Terracotta | `#A65335` |
| Secondary accent | Forest green | `#355B45` |
| Reading-page text | Dark brown | `#342A22` |

### 5. How to use the app

1. Start the app using the instructions in **Installation and launch**.
2. Search for a fort or use the type and district filters in the left panel.
3. Select a result to update the dashboard photograph and fort snapshot.
4. Select **History & highlights** to read the longer guide. Scroll with the touchpad or mouse wheel; press **Escape** or use **Back to atlas** to return.
5. Select **Distance from my location** to request an approximate internet-based location. If the lookup fails, use **Enter coordinates manually**.
6. Select **Open location in Maps** to open the fort, or a directions link when a starting location is available.

### 6. Installation and launch

#### Requirements

- Windows 10 or later
- Python 3.10 or later with Tkinter included
- Pillow, installed from `requirements.txt`, for local photograph processing and display
- Internet access only for online location lookup and opening Google Maps

The fort catalogue and photographs are stored locally. Browsing the collection does not require a server or a browser.

#### Set up a virtual environment

Open PowerShell and run:

```powershell
cd "D:\Projects\CTPS\SEM1 PROJ"
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If the `py` launcher is unavailable, use the full path to your Python executable. For the Python installation used during project development:

```powershell
& "C:\Users\PC\AppData\Local\Python\pythoncore-3.12-64\python.exe" -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Close the Sahyadri Fort Atlas window to exit.

### 7. Project structure

```text
SEM1 PROJ/
├── app.py                    # Desktop app entry point
├── README.md                 # Project report and setup guide
├── forts.json                # Local fort catalogue and visitor information
├── distance_calc.py          # Haversine straight-line distance calculation
├── fort_catalog.py           # Console catalogue listing example
├── single_fort.py            # Console single-fort example
├── requirements.txt          # Python package requirements
├── fort_atlas/
│   ├── config.py              # Shared paths and colour palette
│   ├── data.py                # Loads the local JSON catalogue
│   ├── visuals.py             # Optional Pillow image imports
│   ├── layout.py              # Dashboard layout, panels, and glass effect
│   ├── animation.py           # Hero image, intro, and panel animations
│   ├── browsing.py            # Search, filters, selection, and map links
│   ├── location.py            # Location lookup and distance display
│   └── details.py             # History page and scrolling behavior
├── assets/forts/              # Local photographs and their credits
└── tests/                     # Existing automated checks
```

`atlas_map.py` is not used by the current desktop application. Launch the project through `app.py`.

### 8. Fort data and photographs

Each entry in `forts.json` stores an ID, English and Marathi names, district, fort type, elevation, coordinates, tagline, history, timeline moments, highlights, approach information, suggested visit time, and safety note. The app uses each fort's ID to find a matching image in `assets/forts/`.

Photo attribution and license information is recorded in [`assets/forts/CREDITS.txt`](assets/forts/CREDITS.txt). If you add a photograph, keep its file name aligned with the fort ID and add its attribution and license to that credits file.

### 9. Distance calculation and external services

The app estimates the starting location from the device's public internet address using `ipapi.co`, with `ipwho.is` as a fallback. This is an approximate city or regional location; it is not GPS and may not match the visitor's exact position. The app can instead calculate from coordinates entered manually.

The distance is calculated with the Haversine formula and is a straight-line estimate, not driving or trekking distance. Google Maps is opened separately for map viewing or route planning. Internet access is required for these online features.

### 10. Testing

The repository includes checks for loading the local fort catalogue, the distance calculation, fort selection and filtering, and the intro/panel animation. Run them from the project folder with:

```powershell
python -m unittest discover -s tests -v
```

The UI checks open a Tkinter window and therefore require a working desktop session.

### 11. Current limitations and future improvements

- Historical entries marked `[to verify]` in `forts.json` need to be checked against reliable sources before the app is used as a formal history reference.
- Internet-based location lookup can fail or return an approximate result; manual coordinate entry is available as a fallback.
- The current catalogue is limited to the eight forts included in `forts.json`.
- Future work could add sourced references for each historical entry, more forts and languages, and an offline route or trail guide.

### 12. Summary

Sahyadri Fort Atlas is a modular Python desktop application that combines a local fort catalogue and photo collection with search, visitor notes, history, distance estimation, and map links. Its data, visual design, and UI behavior are separated into files so the project can be maintained and expanded more easily.
#   T r e k - W i t h - M e  
 