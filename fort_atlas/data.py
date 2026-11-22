"""Local fort catalogue loading."""
import json
from .config import DATA_FILE

def load_forts():
    with DATA_FILE.open(encoding="utf-8") as file:
        return json.load(file)
