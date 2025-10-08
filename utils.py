import json
from pathlib import Path


def ensure_dirs():
    Path("output").mkdir(parents=True, exist_ok=True)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)