# Trek With Me

## Desktop Application Project Report

### Project information

| Item | Details |
| --- | --- |
| Project name | Trek With Me |
| Application type | Local Windows desktop application |
| Language and interface | Python and Tkinter |
| Main data source | Local `forts.json` file |
| Catalogue size | Twelve Maharashtra forts, including eight in Pune district |

## 1. Abstract

Trek With Me is a desktop guide for visitors exploring historic forts in Maharashtra. It combines a searchable fort catalogue, locally stored photographs, short history and highlight notes, visitor guidance, distance estimates, and map links in one application. Fort information and photographs are included with the project so that the main collection can be browsed without a website or server.

## 2. Problem statement

Fort information is often spread across different pages and services. Visitors may need to search separately for a fort's background, location, visiting time, approach, and safety guidance. Trek With Me brings these details together in one desktop interface and makes it easy to move between forts.

## 3. Aim and objectives

The aim is to provide a simple desktop guide to the forts in the project catalogue.

The application is designed to:

- Search and filter forts by name, district, and type.
- Display a matching photograph and a quick visitor snapshot for the selected fort.
- Present history, timeline moments, highlights, approach information, visit time, and safety notes.
- Estimate distance from an approximate or manually entered starting location.
- Open a fort or a directions link in Google Maps.
- Keep the interface and data modular so the project can be extended.

## 4. Scope

The current catalogue includes Lohagad, Raigad, Rajgad, Sinhagad, Sindhudurg, Pratapgad, Shivneri, Panhala, Torna, Purandar, Visapur, and Tikona. Eight are in Pune district. The app reads records from `forts.json` and looks for a corresponding photograph in `assets/forts/` using each record's ID. New records also contain source links for their history and visitor details.

The app is a desktop information guide. It does not book trips, provide live trail conditions, or calculate road or trekking distances.

## 5. Main features

| Feature | Description |
| --- | --- |
| Your Journey | Start from the home screen, choose from one dropdown containing every fort (marked Hill or Sea), then open the selected fort dashboard. |
| Fort snapshot | View the selected fort's photograph, names, district, type, elevation, suggested visit time, and safety note. |
| History and highlights | Use the dashboard button to read the selected fort's full history, timeline, highlights, route, and safety notes. |
| Intro and dashboard | See a brief full-screen intro, then a home screen using the supplied fort photo and a **Start Your Journey** button. |
| App branding | Use the supplied logo in the dashboard header, intro screen, and Windows app icon. |
| Distance from my location | Request an approximate internet-based location and calculate straight-line distance to the selected fort. |
| Manual starting point | Enter latitude and longitude if the online lookup fails or a chosen starting point is preferred. |
| Maps | Open Google Maps from the Discover header or selected fort's history guide; use a starting point for directions. |
| Scrolling | Scroll the history page with a mouse wheel or Windows touchpad gesture. |

## 6. Interface design

The Discover dashboard uses a full-width fort photograph with a dark forest and heritage gold header. Fort Collection uses a lighter cream and sand reading view for the search results and longer guides.

| UI role | Colour | Hex value |
| --- | --- | --- |
| Main dashboard background | Deep ink green | `#17201B` |
| Panel controls | Muted green | `#354139` |
| Main light text | Warm white | `#F9F7F1` |
| Secondary text | Soft sage grey | `#C8CDC4` |
| Main highlight | Heritage gold | `#D5B83E` |
| Reading-page background | Cream | `#F7F1E5` |
| Reading-page cards | Sand beige | `#E7D6B5` |
| Heritage accent | Terracotta | `#A65335` |
| Secondary accent | Forest green | `#355B45` |
| Reading-page text | Dark brown | `#342A22` |

## 7. Application workflow

1. The app loads the fort records from `forts.json` and opens Home with the supplied photo.
2. Home shows the supplied fort photograph and the **Start Your Journey** button.
3. **Start Your Journey** opens the fort picker with every hill and sea fort in one dropdown.
4. **View fort** opens the selected fort photograph dashboard; **History & highlights** opens its complete guide.
5. The visitor can calculate a distance in Fort Collection, or open Maps from Discover or the full guide.

## 8. Installation and launch

### Requirements

- Windows 10 or later.
- Python 3.10 or later with Tkinter installed.
- Pillow, installed from `requirements.txt`, for photo processing and display.
- Internet access for online location lookup and Google Maps. The local catalogue can be browsed offline.

### Run from PowerShell

From the project folder, create a virtual environment, install the dependency, and run the app:

```powershell
cd "D:\Projects\CTPS\SEM1 PROJ"
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If the `py` launcher is unavailable, replace `py -3` with the full path to your Python executable. Close the Trek With Me window to exit.

### Build a Windows executable

Install PyInstaller and build the single-windowed executable with the fort data and image folder bundled:

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name TrekWithMe --icon "assets/trek_with_me.ico" --add-data "forts.json:." --add-data "assets:assets" app.py
```

The executable is created at `dist\TrekWithMe.exe`. Build it on Windows for Windows.

## 9. Project structure

```text
SEM1 PROJ/
├── app.py                    # Desktop application entry point
├── README.md                 # This project report and setup guide
├── forts.json                # Local fort catalogue and visitor information
├── distance_calc.py          # Haversine straight-line distance calculation
├── fort_catalog.py           # Console catalogue example
├── single_fort.py            # Console single-fort example
├── requirements.txt          # Python package requirements
├── trek_with_me/
│   ├── config.py              # Shared theme colours and paths
│   ├── data.py                # Loads the local JSON catalogue
│   ├── visuals.py             # Optional Pillow image imports
│   ├── layout.py              # Dashboard and navigation
│   ├── animation.py           # Hero and intro animations
│   ├── browsing.py            # Fort search, navigation, and map links
│   ├── location.py            # Location lookup and distance display
│   └── details.py             # Collection guide layout and scrolling behavior
├── assets/trek_with_me_logo.png # Brand logo used in the interface
├── assets/trek_with_me.ico    # Windows executable icon
├── assets/home_hero.jpg       # Supplied photograph for the home screen
├── assets/forts/              # Local fort photographs and credits
└── tests/                     # Existing automated checks
```

`atlas_map.py` is not used by the current desktop app. Run the application through `app.py`.

## 10. Data and photograph handling

Each fort record includes an ID, English and Marathi names, district, type, elevation, latitude and longitude, tagline, history text, timeline moments, highlights, approach information, suggested visit time, and a safety note. The newly added entries include source links. The fort ID is used to match the image filename.

Photograph attributions and license details are listed in [`assets/forts/CREDITS.txt`](assets/forts/CREDITS.txt). Keep the photo filename aligned with the fort ID and add attribution when adding images.

## 11. Distance and external services

For **Distance from my location**, the app requests an approximate location based on the device's public internet address from `ipapi.co`, then tries `ipwho.is` if needed. This is an approximate city or regional location, not GPS; results can be inaccurate. Manual latitude and longitude entry is available as an alternative.

The Haversine calculation returns straight-line distance. It is not driving, walking, or trekking distance. Google Maps opens separately for map viewing or route planning. Online location lookup and Maps require an internet connection.

## 12. Testing

The repository includes automated checks for:

- Loading the twelve local records and Marathi names.
- The Haversine distance calculation.
- Selecting and filtering forts in the desktop interface.
- The intro screen and side-panel animation.

Run the checks from the project folder:

```powershell
python -m unittest discover -s tests -v
```

The interface checks open a Tkinter window and require a desktop session.

## 13. Limitations and future work

- History and timeline entries marked `[to verify]` in `forts.json` need reliable source checking before being treated as verified history.
- Internet location is approximate and depends on external services.
- The catalogue currently contains twelve forts.
- Future versions could include sourced references for each fort, more forts and languages, and offline route guidance.

## 14. Conclusion

Trek With Me brings a local Maharashtra fort catalogue, photographs, visitor guidance, history, distance estimates, and map links into one modular Python desktop app. The project separates the user interface, data loading, location features, and visual behavior to support future improvements.
