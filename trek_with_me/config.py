"""Shared paths and visual theme for the desktop application."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "forts.json"
PHOTO_DIR = ROOT / "assets" / "forts"
LOGO_FILE = ROOT / "assets" / "trek_with_me_logo.png"
HOME_PHOTO_FILE = ROOT / "assets" / "home_hero.jpg"
COLORS = {
    "ink": "#17201B",
    "panel": "#27312B",
    "panel_light": "#354139",
    "white": "#F9F7F1",
    "muted": "#C8CDC4",
    "lime": "#D5B83E",
    "line": "#68736A",
    "cream": "#F7F1E5",
    "terracotta": "#A65335",
    "forest": "#355B45",
    "sand": "#E7D6B5",
    "text": "#342A22",
}
