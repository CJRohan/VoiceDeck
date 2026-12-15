from pathlib import Path
import json

BASE = Path(__file__).resolve().parent.parent / "models"
config = json.loads((BASE / "config.json").read_text())
threshold = config["confidence_threshold"]
if type(threshold) not in (int, float) or not 0 <= threshold <= 1:
    raise ValueError("confidence_threshold must be between 0 and 1")
labels = json.loads((BASE / config["categories_file"]).read_text())
