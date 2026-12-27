"""Command line options and CSV loading."""

import argparse
import re
import warnings
from pathlib import Path

import numpy as np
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
    parser.add_argument(
        "--no-db", action="store_true",
        help="run without a database: save the CSVs and answer queries from memory",
    )
    return parser.parse_args()


def read_env_value(path, name):
    """Return a setting from a .env file, or None if it is absent or blank."""
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, _, value = line.partition("=")
        value = value.strip().strip("\"'")
        if key.strip() == name and value:
            return value
    return None


def read_csv(path):
    """Read every value as text. Lines with too many fields are skipped and remembered."""
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", pd.errors.ParserWarning)
            # The header is read as a normal line. Otherwise pandas quietly treats an extra
            # field on the first data line as a row label.
            table = pd.read_csv(path, dtype=str, header=None, on_bad_lines="warn")
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as error:
        raise SystemExit(f"Could not read {path.name}: {error}")

    bad_lines = [
        int(number)
        for warning in caught
        for number in re.findall(r"Skipping line (\d+)", str(warning.message))
    ]
    table.columns = table.iloc[0]
    table = table.iloc[1:].reset_index(drop=True).rename_axis(columns=None)
    if bad_lines:
        # Keep the index in step with the file, so later rejections report the right line.
        lines = np.setdiff1d(np.arange(2, len(table) + len(bad_lines) + 2), bad_lines)
        table.index = lines - 2
    table.attrs["bad_lines"] = bad_lines
    return table


def load_table(data_dir, name):
    path = data_dir / f"{name}.csv"
    if not path.is_file():
        raise SystemExit(f"Missing file: {path}")

    table = read_csv(path)

    missing = [c for c in REQUIRED_COLUMNS[name] if c not in table.columns]
    if missing:
        raise SystemExit(f"{path.name} is missing columns: {', '.join(missing)}")
    return table


def load_all(data_dir):
    return {name: load_table(data_dir, name) for name in REQUIRED_COLUMNS}
