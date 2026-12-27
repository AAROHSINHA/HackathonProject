# Mini Clinical Data Platform

Dumroo Hackathon 2026, Problem 3 (Healthcare).

This project turns four raw patient files into one clean, private dataset that can be queried. It answers only with patient counts and never shows an individual record.

## The research question

> How many patients aged 18 or over when they started metformin, with type 2 diabetes, had at least one HbA1c above 5.7% after their first metformin date?

**Answer on the provided data: 66.**

The pipeline counts this and prints it at the end of every run. The question and its filters are stored in the code, the answer is not.

## Quick start

Python 3.12 is needed. No database is required for this route.

```powershell
python -m venv pipeline\.venv
.\pipeline\.venv\Scripts\python.exe -m pip install -r pipeline\requirements.txt
.\pipeline\.venv\Scripts\python.exe pipeline\run.py --data-dir sample_data --no-db
```

Replace `sample_data` with the folder that holds the four CSV files. Database, API and website setup are in [SETUP.md](SETUP.md).

## How it works

```
4 CSV files -> ingest -> clean -> shift dates -> replace IDs -> CSVs and PostgreSQL -> counts
```

| Step | What happens |
|---|---|
| Ingest | Checks that each file exists, can be read and has the required columns |
| Clean | Removes duplicates, checks dates, units and values, adds generic drug names, rejects records for unknown patients |
| Shift dates | Moves all of a patient's dates back by the same 30 to 365 days. Ages are worked out first |
| Anonymise | Drops names, addresses and ID numbers. Patient and visit IDs become keyed hashes (HMAC-SHA256) |
| Query | Returns a count. Any count under 10 is refused |

Every rejected row is written to `output/rejected_rows.csv` with its file, line number and reason. `output/cleaning_report.csv` shows how many rows each rule affected.

## Queries

A query is one line of JSON.

| Field | Meaning |
|---|---|
| `condition` | SNOMED code or diagnosis name |
| `drug` | Drug name or code |
| `lab` | LOINC code |
| `above`, `below` | Limits on the lab result, used with `lab` |
| `min_age`, `max_age` | Age at the first drug start, else first diagnosis, else the test |
| `after_first_drug` | `true` counts only tests on a later day than the first drug start |

At least one of `condition`, `drug` or `lab` is needed.

```json
{"condition": "44054006"}
```

## Bad input

| Input | Response |
|---|---|
| HbA1c in the wrong unit or with an impossible value | Row rejected |
| Impossible or future date | Row rejected |
| Record for an unknown patient | Row rejected |
| Event dated before birth | Row rejected |
| Exact duplicate row | One copy kept |
| Line with too many values | Line rejected |
| Query matching fewer than 10 patients | Refused |
| Unknown field, impossible age, or a name not in the data | Error message |

To try the file checks, copy the data folder, add bad rows to the copy and run the pipeline on it with `--no-db`. Use `--out-dir` to keep your earlier output.

## Website

An extra feature, so that researchers do not need to write JSON. It has a dropdown mode and a chat mode for plain-English questions. Chat mode uses Google Gemini only to turn a question into filters. The model receives the question and the lists of diagnosis, drug and test names, never patient records.

## Limits

- Only HbA1c values are checked against a sensible range.
- The under 10 rule checks one query at a time, so two counts can still be subtracted.
- Dates move by less than a year, and very high ages are not grouped.
- The drug ingredient and brand lists still need checking against a drug database.
- There are no logins and no limit on requests. The website is not meant for public use yet.

## Project layout

| Folder | Contents |
|---|---|
| `pipeline/` | Loading, cleaning, date shifting, anonymising and the command-line query |
| `backend/` | FastAPI query API and database models |
| `frontend/` | React website |

## Data

Coherent Data Set, MITRE, CC BY 4.0. All patients are synthetic. The data is not included in this repository.
