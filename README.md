# **For setup, see [SETUP.md](SETUP.md)**

### [Detailed design (PDF)](docs/Detailed_Design.pdf)

## Mini Clinical Data Platform

Dumroo Hackathon 2026, Problem 3 (Healthcare).

Hospitals keep patient information in several files: who the patients are, what illnesses they have, what medicines they take and what their test results say. These files contain mistakes and repeated rows, and they also hold private details such as names and addresses.

This project turns them into one clean, private dataset that a researcher can query. It removes personal details, records every row it rejects, and only ever answers with a number of patients.

## The research question

> How many patients aged 18 or over when they started metformin, with type 2 diabetes, had at least one HbA1c above 5.7% after their first metformin date?

**Answer: 66 patients.** It is counted from the data every time, not written into the pipeline.

## System design

![System design](docs/images/system-design.png)

## Data ingestion

![Data ingestion](docs/images/data-ingestion.png)

One command loads the four CSV files from any folder with the same layout. If a file is missing, unreadable or lacks a needed column, the run stops with a clear message, so incomplete data never produces a wrong answer.

## Data cleaning

The goals are to protect privacy, keep what queries need, and make the data trustworthy.

| Table | What happens |
|---|---|
| All | Exact duplicates are removed, dates are put in one format, and every rejected row is logged with its file, line number and reason |
| Patients | Only ID, birth date, death date and gender are kept. Impossible birth dates and ages over 120 are rejected |
| Conditions | Rows with no code or valid start date are rejected. A stop date before the start is blanked |
| Medications | Cost and payer columns are dropped. Each drug gets a generic name. 70 stop dates before the start were blanked |
| Observations | 1,249 duplicates removed, 27,443 unit labels made consistent, 2,144 ECG pictures and signals blanked |

A result in the wrong unit is rejected rather than converted, because converting would be a guess.

## Privacy

**Anonymisation.** Names, addresses and ID numbers are removed. Patient and visit IDs are replaced using a keyed hash (HMAC-SHA256) with a secret key. The same patient always gets the same code, so their records stay linked, and without the key nobody can work the code out.

**Date shifting.** Dates can identify someone, but queries depend on them, so they are moved and not dropped. Each patient's dates all move back by the same 30 to 365 days. The gaps between events stay the same. Ages are worked out first, so the research answer does not change.

**Generic drug names.** The same medicine appears with different strengths, forms and brand names. Each description is matched against a list of ingredients and a list of brands, so one search finds every form. 164 descriptions became 131 generic names.

## Queries

The researcher never sees the stored records. A question can filter by diagnosis, drug, lab result, age, and whether a test came after the drug was first started. Any count under 10 is refused.

```text
{"condition": "44054006"}    ->  {"count": 382}
{"condition": "427089005"}   ->  {"refused": "Count is under 10, so it cannot be shown."}
```

## Breaking the pipeline

The checks are part of the pipeline itself, so they apply to any data folder and any question.

| Bad data in the files | Response |
|---|---|
| HbA1c in the wrong unit, or with an impossible value | Row rejected |
| A lab unit different from the test's usual unit | Row rejected |
| An impossible date such as 30 February | Row rejected |
| A record for an unknown patient | Row rejected |
| A prescription dated before birth | Row rejected |
| The same row twice | One copy kept |
| A line with too many values | Line rejected |

| Bad question | Response |
|---|---|
| A diagnosis that very few patients have | Refused |
| A drug that is not in the data | Error message |
| An age of -5, or a minimum age above the maximum | Error message |
| A misspelled field such as `min_agee` | Error message |
| Text that is not valid JSON | Error message |

## Queries that together reveal one person

The under 10 rule looks at one question at a time. If 50 patients have diabetes and 49 have diabetes and were born before a certain year, both are shown, but the difference reveals one person. This is how I would handle it:

1. Ask users to log in, so every question belongs to a known person.
2. Remember each user's questions and the group of patients behind each answer.
3. Refuse a new question whose group differs from an earlier one by only 1 to 9 patients.
4. Limit the number of questions per day.
5. For public users, round counts to the nearest 5.

## My own feature: a website for researchers

An API expects medical codes and structured text, which many researchers do not know, so a simple question could still need a programmer. That gave me the idea of a website with two ways to ask.

- **Dropdown mode:** pick a diagnosis, drug or lab test from searchable lists, and add ranges.
- **Chat mode:** type the question in plain English. Google Gemini turns it into the same filters. It sees only the question and the lists of names, never patient records.

In both modes the number comes from the database, the same privacy rule applies, and each answer shows what was counted.

## Limits

- Only HbA1c results are checked against a sensible range.
- Two allowed queries can still be compared to learn about a few people.
- Dates move by less than a year, and very high ages are not grouped.
- The drug ingredient and brand lists were drafted with AI help and still need checking against a drug database.
- Dates written in a different format are rejected, not converted.
- Chat mode depends on an outside service. Dropdown mode works without it.

## What I left out, and why

- **Logins and query history:** a serious piece of work in itself. The site is not meant for public use yet.
- **A request limit:** needed once strangers can reach the service.
- **Unit conversion:** a wrong unit label can also mean a wrong number.
- **Reading ECG pictures and signals:** no query needs them, and they cannot be checked for personal details.
- **Automated tests:** I tested by hand with made-up bad rows and queries.

## AI log

**Used for:** Claude for the frontend, help with the pipeline and backend code, first drafts of the ingredient and brand lists, and drafting the design document. Google Gemini inside the product, to turn questions into filters.

**What it got wrong:** the first cleaning code was far more complicated than needed, a frontend change once left the page blank, and a line with an extra value at the top of a file was misread and crashed the run.

**What was changed or rejected:** I asked for simple cleaning steps, kept the visit ID that the first version had dropped, and changed how files are read so such a line is rejected.

**How it was checked:** the research answer, 66, was checked again after changes to cleaning and date shifting.

## Project layout

| Folder | Contents |
|---|---|
| `pipeline/` | Loading, cleaning, date shifting, anonymising and the command-line query |
| `backend/` | FastAPI query API and database models |
| `frontend/` | React website |
| `docs/` | Detailed design and images |

## Data

Coherent Data Set, MITRE, CC BY 4.0. All patients are synthetic. The data is not included in this repository.
