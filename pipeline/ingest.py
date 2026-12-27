"""Command line options and CSV loading."""

import argparse
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent

REQUIRED_COLUMNS = {
    "patients": ["Id", "BIRTHDATE", "DEATHDATE", "GENDER"],
    "conditions": ["PATIENT", "ENCOUNTER", "START", "STOP", "CODE", "DESCRIPTION"],
    "medications": ["PATIENT", "ENCOUNTER", "START", "STOP", "CODE", "DESCRIPTION"],
    "observations": [
        "PATIENT", "ENCOUNTER", "DATE", "CODE",
        "DESCRIPTION", "VALUE", "UNITS", "TYPE",
    ],
}


def parse_args():
    parser = argparse.ArgumentParser(description="Clean the clinical CSV files.")
    parser.add_argument(
        "--data-dir", required=True, type=Path,
        help="folder with patients, conditions, medications and observations CSVs",
    )
    parser.add_argument(
        "--out-dir", type=Path, default=PROJECT_DIR / "output",
        help="folder for the cleaned CSVs (default: <project>/output)",
    )
    return parser.parse_args()


def load_table(data_dir, name):
    path = data_dir / f"{name}.csv"
    if not path.is_file():
        raise SystemExit(f"Missing file: {path}")

    # Everything is read as text so that codes and IDs stay exactly as written.
    table = pd.read_csv(path, dtype=str)

    missing = [c for c in REQUIRED_COLUMNS[name] if c not in table.columns]
    if missing:
        raise SystemExit(f"{path.name} is missing columns: {', '.join(missing)}")
    return table


def load_all(data_dir):
    return {name: load_table(data_dir, name) for name in REQUIRED_COLUMNS}
