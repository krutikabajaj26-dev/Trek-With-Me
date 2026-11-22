# ==============================================================================
# File: single_fort.py
# Purpose: Store information about a single fort (Lohagad) in a dictionary 
#          and display its key attributes using Python f-strings.
# ==============================================================================

import sys

# Keep Marathi names printable in Windows PowerShell's default console encoding.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# We define a dictionary called 'fort' using curly brackets { }
fort = {
    # Unique identifier used for lookups in code
    "id": "lohagad",
    # English display name
    "name": "Lohagad Fort",
    # Marathi native script name
    "marathi_name": "किल्ले लोहगड",
    # Administrative district in Maharashtra
    "district": "Pune",
    # Classification: "hill" fort or "sea" fort
    "kind": "hill",
    # Height above sea level in meters (a whole number, so no quotes)
    "elevation_m": 1033,
    # GPS coordinates: Latitude and Longitude (decimal numbers, no quotes)
    "lat": 18.7089,
    "lon": 73.4767,
    # Short catchy description for summary cards
    "tagline": "The Iron Fort known for its Vinchukata ridge",
    # Historical significance (tagged '[to verify]' until checked with official records)
    "significance": "[to verify] Captured by Chhatrapati Shivaji Maharaj in 1648; later used by Nana Phadnavis to guard state treasury."
}

# Print a header banner
print("=== SAHYADRI FORT ATLAS: PREVIEW ===")

# An f-string lets us inject dictionary values directly inside text using { }
print(f"Fort Name     : {fort['name']} ({fort['marathi_name']})")
print(f"Location      : District {fort['district']} [{fort['lat']}, {fort['lon']}]")
print(f"Type & Height : {fort['kind'].capitalize()} Fort, {fort['elevation_m']}m above sea level")
print(f"Tagline       : {fort['tagline']}")
print(f"History Note  : {fort['significance']}")

