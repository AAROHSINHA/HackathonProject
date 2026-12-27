# Setup

All commands are run from the project folder. They are written for Windows PowerShell. On macOS or Linux, use `pipeline/.venv/bin/python` in place of `.\pipeline\.venv\Scripts\python.exe`, and `/` in paths.

## What you need

| Part | Needed |
|---|---|
| Pipeline | Python 3.12 |
| Database and API | PostgreSQL |
| Website | Node.js 20.19 or newer |

## 1. Data

Put `patients.csv`, `conditions.csv`, `medications.csv` and `observations.csv` in one folder, for example `sample_data`. The folder name is passed with `--data-dir`.

## 2. Pipeline

Install once:

```powershell
python -m venv pipeline\.venv
.\pipeline\.venv\Scripts\python.exe -m pip install -r pipeline\requirements.txt
```

### Without a database

```powershell
.\pipeline\.venv\Scripts\python.exe pipeline\run.py --data-dir sample_data --no-db
```

### With a database

Create an empty PostgreSQL database. With Docker, this starts one:

```powershell
docker run --name cohort-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=hackathon -p 5432:5432 -d postgres:17
```

Copy the example settings and set `DATABASE_URL` in `backend\.env`:

```powershell
Copy-Item backend\.env.example backend\.env
```

```
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/hackathon
```

Then run the pipeline. Each run replaces the tables in the database.

```powershell
.\pipeline\.venv\Scripts\python.exe pipeline\run.py --data-dir sample_data
```

### Options

| Option | Meaning |
|---|---|
| `--data-dir` | Folder with the four CSV files (required) |
| `--out-dir` | Folder for the cleaned CSVs, `output` by default |
| `--no-db` | Do not load a database |

The key for the made-up IDs is `SECRET_KEY` in `pipeline\.env`. If it is missing, one is created on the first run. Keep it private. A different key gives different IDs and date shifts, but the same counts.

## 3. Querying from the terminal

After a run, the research question and its answer are printed, followed by a `QUERY>` prompt. Paste one line of JSON, or press Enter on an empty line to quit.

To open the prompt again on the files already in `output`:

```powershell
.\pipeline\.venv\Scripts\python.exe pipeline\query.py
```

## 4. API

The database must be loaded first.

```powershell
python -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

The API runs at http://localhost:8000 and its documentation at http://localhost:8000/docs. Restart it after loading new data.

| Endpoint | Purpose |
|---|---|
| `POST /count` | Filters in, patient count out |
| `POST /ask` | Plain-English question in, count out |
| `GET /options` | Lists used by the dropdowns |

For plain-English questions, set `GEMINI_API_KEY` in `backend\.env`. Without it, only the built-in example questions work and everything else is unaffected.

## 5. Website

In a second terminal, from the project folder:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The API must be running.

## Problems

| Message | Fix |
|---|---|
| `Missing file` | Check the path given to `--data-dir` |
| `Database libraries are missing` | Install `pipeline\requirements.txt` |
| `Could not use the database` | Check that PostgreSQL is running and `DATABASE_URL` is right, or use `--no-db` |
