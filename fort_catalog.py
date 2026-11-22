# ==============================================================================
# File: fort_catalog.py
# Purpose: Load multiple forts from a JSON file and display them using a loop.
# ==============================================================================

# Python's built-in modules (no installation needed)
import json
import os
import sys

# Keep Marathi names printable in Windows PowerShell's default console encoding.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Find the exact folder where this script lives, so it finds forts.json every time
folder = os.path.dirname(__file__)
file_path = os.path.join(folder, "forts.json")

# Open the JSON file in read mode ("r") with utf-8 encoding for Marathi script
with open(file_path, "r", encoding="utf-8") as file:
    # json.load reads the file and converts it into a Python list of dictionaries
    forts = json.load(file)

# Display a header showing the total count using len()
print(f"=== SAHYADRI FORT ATLAS: {len(forts)} FORTS LOADED ===")

# Loop through each fort one by one
# enumerate(..., start=1) gives us a number counter (1, 2, 3...) for each item
for index, fort in enumerate(forts, start=1):
    print(f"\n[{index}] {fort['name']} ({fort['marathi_name']})")
    print(f"    District  : {fort['district']}")
    print(f"    Category  : {fort['kind'].capitalize()} Fort | Elevation: {fort['elevation_m']}m")
    print(f"    Tagline   : {fort['tagline']}")
