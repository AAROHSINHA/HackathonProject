"""Runs the pipeline: load, clean, shift dates, replace IDs, save and load the database."""

from anonymise import anonymise_tables, load_secret_key
from date_shift import shift_tables
from ingest import load_all, parse_args
from load_db import load_database
from preprocess import clean_all, save_all
from query import query_loop


def main():
    args = parse_args()

    print(f"Loading from {args.data_dir}")
    raw_tables = load_all(args.data_dir)

    print("Cleaning")
    tables, report = clean_all(raw_tables)

    key = load_secret_key()

    print("Shifting dates")
    tables = shift_tables(tables, key)

    print("Anonymising")
    tables = anonymise_tables(tables, key)

    print(f"Saving to {args.out_dir}")
    save_all(tables, report, args.out_dir)

    print()
    for name, df in tables.items():
        print(f"{name}: {len(raw_tables[name])} rows in, {len(df)} rows out")
    print()
    print(report.summary().to_string(index=False))

    if args.no_db:
        print("\nSkipping the database (--no-db).")
    else:
        load_database(tables, report)
    query_loop(tables)


if __name__ == "__main__":
    main()
