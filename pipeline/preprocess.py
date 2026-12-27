"""Cleaning steps for the four tables, followed by the checks that span them."""

import re

import pandas as pd

from constants.BRAND_MAP import BRAND_MAP
from constants.INGREDIENTS import INGREDIENTS
from ingest import REQUIRED_COLUMNS

DATE_FORMAT = "%Y-%m-%d"
TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%SZ"

HBA1C_CODE = "4548-4"
HBA1C_UNIT = "%"
HBA1C_RANGE = (2, 20)

# (LOINC code, unit found, unit to use). Only the label changes, never the value.
UNIT_LABELS = [
    ("1742-6", "[iU]/L", "U/L"),
    ("1920-8", "[iU]/L", "U/L"),
    ("6768-6", "[iU]/L", "U/L"),
    ("33914-3", "mL/min", "mL/min/{1.73_m2}"),
    ("10834-0", "g/L", "g/dL"),
]


class Report:
    """Keeps track of what was removed or changed, without any patient data."""

    def __init__(self):
        self.rejected = []
        self.counts = []

    def count(self, table, action, rule, rows):
        if rows:
            self.counts.append((table, action, rule, int(rows)))

    def reject(self, df, mask, table, reason):
        """Drop the masked rows and remember their line numbers."""
        if mask.any():
            # +2 covers the header line and the zero-based index.
            self.rejected.append(pd.DataFrame(
                {"file": f"{table}.csv", "row": df.index[mask] + 2, "reason": reason}
            ))
            self.count(table, "rejected", reason, mask.sum())
        return df[~mask].copy()

    def rejected_rows(self):
        if not self.rejected:
            return pd.DataFrame(columns=["file", "row", "reason"])
        return pd.concat(self.rejected, ignore_index=True)

    def summary(self):
        return pd.DataFrame(self.counts, columns=["file", "action", "rule", "rows"])


# Shared steps

def remove_duplicates(df, table, report):
    # Runs before any column is dropped, so only fully identical rows match.
    return report.reject(df, df.duplicated(), table, "exact duplicate")


def keep_columns(df, table):
    return df[REQUIRED_COLUMNS[table]].copy()


def parse_dates(df, column, fmt, table, report):
    """Convert a text column to dates. Unreadable values become blank."""
    parsed = pd.to_datetime(df[column], format=fmt, errors="coerce")
    unreadable = df[column].notna() & parsed.isna()
    report.count(table, "blanked", f"unreadable {column}", unreadable.sum())
    df[column] = parsed
    return df


def reject_blank_code(df, table, report):
    return report.reject(df, df["CODE"].isna(), table, "blank CODE")


def reject_bad_date(df, column, table, report):
    df = report.reject(df, df[column].isna(), table, f"missing or unreadable {column}")
    future = df[column] > pd.Timestamp.today()
    return report.reject(df, future, table, f"{column} in the future")


def fix_stop_before_start(df, table, report):
    wrong = df["STOP"] < df["START"]
    df["flag_stop_before_start"] = wrong
    df.loc[wrong, "STOP"] = pd.NaT
    report.count(table, "blanked", "STOP before START", wrong.sum())
    return df


# Patients

def reject_bad_ids(df, report):
    bad = df["Id"].isna() | df["Id"].duplicated(keep=False)
    return report.reject(df, bad, "patients", "missing or repeated Id")


def flag_death_before_birth(df, report):
    df["flag_death_before_birth"] = df["DEATHDATE"] < df["BIRTHDATE"]
    report.count("patients", "flagged", "death before birth", df["flag_death_before_birth"].sum())
    return df


def clean_patients(raw, report):
    df = remove_duplicates(raw, "patients", report)
    df = keep_columns(df, "patients")
    df = reject_bad_ids(df, report)
    df = parse_dates(df, "BIRTHDATE", DATE_FORMAT, "patients", report)
    df = parse_dates(df, "DEATHDATE", DATE_FORMAT, "patients", report)
    df = reject_bad_date(df, "BIRTHDATE", "patients", report)
    return flag_death_before_birth(df, report)


# Conditions

def clean_conditions(raw, report):
    table = "conditions"
    df = remove_duplicates(raw, table, report)
    df = keep_columns(df, table)
    df = reject_blank_code(df, table, report)
    df = parse_dates(df, "START", DATE_FORMAT, table, report)
    df = parse_dates(df, "STOP", DATE_FORMAT, table, report)
    df = reject_bad_date(df, "START", table, report)
    return fix_stop_before_start(df, table, report)


# Medications

def add_medication_days(df):
    df["START_DATE"] = df["START"].dt.normalize()
    df["STOP_DATE"] = df["STOP"].dt.normalize()
    return df


def has_word(text, word):
    # Whole words only, so "fentanyl" is not found inside "sufentanil".
    return re.search(rf"\b{re.escape(word)}\b", text) is not None


def generic_name(description):
    """Ingredients named in the description, or implied by a brand in it."""
    text = " ".join(description.lower().split())
    found = {name for name in INGREDIENTS if has_word(text, name)}
    for brand, ingredients in BRAND_MAP.items():
        if has_word(text, brand):
            found.update(ingredients)
    return " / ".join(sorted(found)) or "unknown"


def add_generic_names(df, report):
    names = {d: generic_name(d) for d in df["DESCRIPTION"].dropna().unique()}
    df["generic_name"] = df["DESCRIPTION"].map(names).fillna("unknown")
    unknown = df["generic_name"] == "unknown"
    report.count("medications", "flagged", "no generic name found", unknown.sum())
    return df


def clean_medications(raw, report):
    table = "medications"
    df = remove_duplicates(raw, table, report)
    df = keep_columns(df, table)
    df = reject_blank_code(df, table, report)
    df = parse_dates(df, "START", TIMESTAMP_FORMAT, table, report)
    df = parse_dates(df, "STOP", TIMESTAMP_FORMAT, table, report)
    df = reject_bad_date(df, "START", table, report)
    df = fix_stop_before_start(df, table, report)
    df = add_generic_names(df, report)
    return add_medication_days(df)


# Observations

def add_numeric_value(df):
    numeric_text = df["VALUE"].where(df["TYPE"] == "numeric")
    df["value_num"] = pd.to_numeric(numeric_text, errors="coerce")
    return df


def normalise_units(df, report):
    for code, old, new in UNIT_LABELS:
        match = (df["CODE"] == code) & (df["UNITS"] == old)
        df.loc[match, "UNITS"] = new
        report.count("observations", "relabelled", f"{code}: {old} to {new}", match.sum())
    return df


def reject_bad_hba1c(df, report):
    wrong_unit = (df["CODE"] == HBA1C_CODE) & (df["UNITS"] != HBA1C_UNIT)
    df = report.reject(df, wrong_unit, "observations", "HbA1c wrong unit")

    bad_value = (df["CODE"] == HBA1C_CODE) & ~df["value_num"].between(*HBA1C_RANGE)
    return report.reject(df, bad_value, "observations", "HbA1c bad value")


def add_observation_day(df):
    df["OBS_DATE"] = df["DATE"].dt.normalize()
    return df


def clean_observations(raw, report):
    table = "observations"
    df = remove_duplicates(raw, table, report)
    df = keep_columns(df, table)
    df = reject_blank_code(df, table, report)
    df = parse_dates(df, "DATE", TIMESTAMP_FORMAT, table, report)
    df = reject_bad_date(df, "DATE", table, report)
    df = add_numeric_value(df)
    df = normalise_units(df, report)
    df = reject_bad_hba1c(df, report)
    return add_observation_day(df)


# Checks across tables

# The date column of each event table that is compared with birth and death.
EVENT_DATES = {
    "conditions": "START",
    "medications": "START",
    "observations": "DATE",
}


def reject_unknown_patients(df, patients, table, report):
    unknown = ~df["PATIENT"].isin(patients["Id"])
    return report.reject(df, unknown, table, "unknown patient")


def reject_before_birth(df, patients, date_column, table, report):
    birth = df["PATIENT"].map(patients.set_index("Id")["BIRTHDATE"])
    early = df[date_column].dt.normalize() < birth
    return report.reject(df, early, table, f"{date_column} before birth")


def flag_after_death(df, patients, date_column, table, report):
    # Kept rather than removed: cause of death records are dated after death.
    death = df["PATIENT"].map(patients.set_index("Id")["DEATHDATE"])
    df["flag_after_death"] = df[date_column].dt.normalize() > death
    report.count(table, "flagged", "dated after death", df["flag_after_death"].sum())
    return df


def apply_cross_table_checks(tables, report):
    patients = tables["patients"]
    for table, date_column in EVENT_DATES.items():
        df = reject_unknown_patients(tables[table], patients, table, report)
        df = reject_before_birth(df, patients, date_column, table, report)
        tables[table] = flag_after_death(df, patients, date_column, table, report)
    return tables


def clean_all(raw_tables):
    report = Report()
    cleaners = {
        "patients": clean_patients,
        "conditions": clean_conditions,
        "medications": clean_medications,
        "observations": clean_observations,
    }
    tables = {name: clean(raw_tables[name], report) for name, clean in cleaners.items()}
    return apply_cross_table_checks(tables, report), report


# Saving

# Columns that hold a full timestamp. All other date columns are written as dates.
TIMESTAMP_COLUMNS = {
    "medications": ["START", "STOP"],
    "observations": ["DATE"],
}


def save_all(tables, report, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)

    for name, df in tables.items():
        df = df.copy()
        for column in TIMESTAMP_COLUMNS.get(name, []):
            df[column] = df[column].dt.strftime(TIMESTAMP_FORMAT)
        df.to_csv(out_dir / f"{name}_clean.csv", index=False, date_format=DATE_FORMAT)

    report.rejected_rows().to_csv(out_dir / "rejected_rows.csv", index=False)
    report.summary().to_csv(out_dir / "cleaning_report.csv", index=False)
