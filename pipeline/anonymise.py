"""Replaces patient and visit IDs with stable made-up IDs."""

import hashlib
import hmac
import os
import secrets
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent / ".env"
KEY_NAME = "SECRET_KEY"

# Which columns hold each kind of ID, per table.
ID_COLUMNS = {
    "patients": {"Id": "P"},
    "conditions": {"PATIENT": "P", "ENCOUNTER": "E"},
    "medications": {"PATIENT": "P", "ENCOUNTER": "E"},
    "observations": {"PATIENT": "P", "ENCOUNTER": "E"},
}


def read_key_from_file(path):
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, _, value = line.partition("=")
        value = value.strip().strip("\"'")
        if name.strip() == KEY_NAME and value:
            return value
    return None


def load_secret_key():
    """Use the key from the environment or .env, creating one on the first run."""
    key = os.environ.get(KEY_NAME) or read_key_from_file(ENV_FILE)
    if key:
        return key.encode()

    key = secrets.token_hex(32)
    with ENV_FILE.open("a", encoding="utf-8") as env:
        env.write(f"\n{KEY_NAME}={key}\n")
    print(f"No {KEY_NAME} found, so a new one was saved to {ENV_FILE}")
    return key.encode()


def make_id(value, prefix, key):
    digest = hmac.new(key, f"{prefix}:{value}".encode(), hashlib.sha256).hexdigest()
    return f"{prefix}_{digest[:16]}"


def replace_ids(column, prefix, key):
    # Each ID is hashed once, however many rows it appears in. Blanks stay blank.
    mapping = {value: make_id(value, prefix, key) for value in column.dropna().unique()}
    return column.map(mapping)


def anonymise_tables(tables, key):
    anonymised = {}
    for name, df in tables.items():
        df = df.copy()
        for column, prefix in ID_COLUMNS[name].items():
            df[column] = replace_ids(df[column], prefix, key)
        anonymised[name] = df
    return anonymised
