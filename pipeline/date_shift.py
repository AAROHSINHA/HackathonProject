"""Moves every date of a patient back by the same number of days.

Ages are worked out from the real dates first, because leap years can change
an age by one when both dates are moved.
"""

import hashlib
import hmac

import pandas as pd

# Never zero, and always backwards so that no date ends up in the future.
MIN_SHIFT_DAYS = 30
MAX_SHIFT_DAYS = 365

DATE_COLUMNS = {
    "patients": ["BIRTHDATE", "DEATHDATE"],
    "conditions": ["START", "STOP"],
    "medications": ["START", "STOP", "START_DATE", "STOP_DATE"],
    "observations": ["DATE", "OBS_DATE"],
}

# The date each row's age is measured on.
AGE_DATE = {
    "conditions": "START",
    "medications": "START",
    "observations": "DATE",
}


def shift_days(patient_id, key):
    """The same patient and key always give the same number of days."""
    digest = hmac.new(key, f"D:{patient_id}".encode(), hashlib.sha256).digest()
    span = MAX_SHIFT_DAYS - MIN_SHIFT_DAYS + 1
    return MIN_SHIFT_DAYS + int.from_bytes(digest[:8], "big") % span


def age_in_years(birth, on):
    # A 29 February birthday counts from 1 March in other years.
    before_birthday = (on.dt.month * 100 + on.dt.day) < (birth.dt.month * 100 + birth.dt.day)
    return on.dt.year - birth.dt.year - before_birthday.astype(int)


def add_ages(tables):
    birth = tables["patients"].set_index("Id")["BIRTHDATE"]
    for name, date_column in AGE_DATE.items():
        df = tables[name]
        df["age_at_event"] = age_in_years(df["PATIENT"].map(birth), df[date_column])


def shift_tables(tables, key):
    """Needs the real patient IDs, so run it before anonymising."""
    shifted = {name: df.copy() for name, df in tables.items()}
    add_ages(shifted)

    days = {pid: shift_days(pid, key) for pid in shifted["patients"]["Id"]}

    for name, df in shifted.items():
        id_column = "Id" if name == "patients" else "PATIENT"
        offset = pd.to_timedelta(df[id_column].map(days), unit="D")
        for column in DATE_COLUMNS[name]:
            df[column] = df[column] - offset
    return shifted
