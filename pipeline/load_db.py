"""Loads the pipeline results into Postgres, using the backend's models."""

import os
import sys

from ingest import PROJECT_DIR, read_env_value
from preprocess import DATE_FORMAT, TIMESTAMP_COLUMNS, TIMESTAMP_FORMAT

BACKEND_DIR = PROJECT_DIR / "backend"
URL_NAME = "DATABASE_URL"
CHUNK_ROWS = 10_000

# Pipeline column -> database column. Patients must stay first, as the rest refer to them.
COLUMNS = {
    "patients": {
        "Id": "id",
        "BIRTHDATE": "birth_date",
        "DEATHDATE": "death_date",
        "GENDER": "gender",
        "flag_death_before_birth": "flag_death_before_birth",
    },
    "conditions": {
        "PATIENT": "patient_id",
        "ENCOUNTER": "encounter_id",
        "START": "start_date",
        "STOP": "stop_date",
        "CODE": "code",
        "DESCRIPTION": "description",
        "age_at_event": "age_at_event",
        "flag_stop_before_start": "flag_stop_before_start",
        "flag_after_death": "flag_after_death",
    },
    "medications": {
        "PATIENT": "patient_id",
        "ENCOUNTER": "encounter_id",
        "START": "start_time",
        "STOP": "stop_time",
        "START_DATE": "start_date",
        "STOP_DATE": "stop_date",
        "CODE": "code",
        "DESCRIPTION": "description",
        "generic_name": "generic_name",
        "age_at_event": "age_at_event",
        "flag_stop_before_start": "flag_stop_before_start",
        "flag_after_death": "flag_after_death",
    },
    "observations": {
        "PATIENT": "patient_id",
        "ENCOUNTER": "encounter_id",
        "DATE": "observed_at",
        "OBS_DATE": "observed_date",
        "CODE": "code",
        "DESCRIPTION": "description",
        "VALUE": "value",
        "value_num": "value_num",
        "UNITS": "units",
        "TYPE": "value_type",
        "age_at_event": "age_at_event",
        "flag_after_death": "flag_after_death",
    },
}


def database_url():
    url = os.environ.get(URL_NAME) or read_env_value(BACKEND_DIR / ".env", URL_NAME)
    # Hosted providers give a plain postgresql:// address.
    if url and url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


def prepare(name, df):
    df = df.copy()
    for column in TIMESTAMP_COLUMNS.get(name, []):
        df[column] = df[column].dt.strftime(TIMESTAMP_FORMAT)
    return df[list(COLUMNS[name])].rename(columns=COLUMNS[name])


def copy_rows(cursor, table, df):
    columns = ", ".join(f'"{column}"' for column in df.columns)
    total = len(df)
    chunks = -(-total // CHUNK_ROWS)
    with cursor.copy(f"COPY {table} ({columns}) FROM STDIN WITH (FORMAT csv)") as copy:
        for number, start in enumerate(range(0, total, CHUNK_ROWS), 1):
            chunk = df.iloc[start:start + CHUNK_ROWS]
            copy.write(chunk.to_csv(index=False, header=False, date_format=DATE_FORMAT))
            done = start + len(chunk)
            print(
                f"  {table}: {done}/{total} rows ({done * 100 // total}%), "
                f"{chunks - number} chunks left",
                flush=True,
            )


def load_database(tables, report):
    """Replace the database contents in one transaction, so a failed run changes nothing."""
    url = database_url()
    if not url:
        print(f"\nNo {URL_NAME} set, so the database was not loaded.")
        return

    try:
        from sqlalchemy import create_engine
        from sqlalchemy.exc import OperationalError
    except ImportError:
        raise SystemExit("Database libraries are missing. Install pipeline/requirements.txt")

    sys.path.insert(0, str(BACKEND_DIR))
    from models import Base

    print("\nLoading the database")
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            Base.metadata.drop_all(connection)
            Base.metadata.create_all(connection)

            with connection.connection.cursor() as cursor:
                # Hosted databases cancel long statements, and a large upload is slow.
                cursor.execute("SET LOCAL statement_timeout = 0")
                for name in COLUMNS:
                    copy_rows(cursor, name, prepare(name, tables[name]))

                rejected = report.rejected_rows().rename(columns={"row": "row_number"})
                copy_rows(cursor, "rejected_rows", rejected)
                copy_rows(cursor, "cleaning_report", report.summary())
    except OperationalError as error:
        raise SystemExit(f"Could not use the database: {error.orig}")
    print("Database loaded")
