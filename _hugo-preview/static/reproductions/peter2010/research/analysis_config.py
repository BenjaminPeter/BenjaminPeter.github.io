"""Read the same configuration for Snakemake jobs and standalone analysis scripts."""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_config(name):
    path = os.environ.get(f"PETER2010_{name.upper()}_CONFIG", ROOT / "config" / f"{name}.json")
    return json.loads(Path(path).read_text())


DATA = load_config("data")
SIMULATION = load_config("simulation")
