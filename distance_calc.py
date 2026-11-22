# ==============================================================================
# File: distance_calc.py
# Purpose: Calculate real-world surface distance between GPS coordinates
#          using Python's built-in math module and the Haversine formula.
# ==============================================================================

import math

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculates great-circle distance (in kilometers) between two GPS points.
    lat1, lon1: First point (latitude, longitude) in degrees
    lat2, lon2: Second point (latitude, longitude) in degrees
    """
    # Average radius of planet Earth in kilometers
    EARTH_RADIUS_KM = 6371.0

    # Trigonometry functions (sin, cos) in Python expect angles in radians, not degrees
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    # The Haversine formula (computes curvature distance across a sphere)
    a = (math.sin(delta_phi / 2) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2)
    
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    # Multiply angular distance by Earth's radius to get kilometers
    distance_km = EARTH_RADIUS_KM * c
    return round(distance_km, 1)

if __name__ == "__main__":
    # Small command-line example; importing this module stays quiet for the web app.
    start_name = "Pune City Center"
    start_lat, start_lon = 18.5204, 73.8567
    dest_name = "Lohagad Fort"
    dest_lat, dest_lon = 18.7089, 73.4767
    dist = haversine_distance(start_lat, start_lon, dest_lat, dest_lon)
    print("=== TREK WITH ME DISTANCE CALCULATOR ===")
    print(f"Starting Point : {start_name} [{start_lat}, {start_lon}]")
    print(f"Destination    : {dest_name} [{dest_lat}, {dest_lon}]")
    print(f"Direct Distance: {dist} km")
