"""JSON configuration loading with basic schema checks."""

from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_json_config(name: str) -> dict:
    path = PROJECT_ROOT / "configs" / f"{name}.json"
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"Configuration must be an object: {path}")
    return data

