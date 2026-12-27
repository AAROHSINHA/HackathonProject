# Setup

Run these from the project folder (Windows PowerShell). `sample_data` is the folder with the four CSV files.

## Terminal

Install once (Python 3.12):

```powershell
python -m venv pipeline\.venv
.\pipeline\.venv\Scripts\python.exe -m pip install -r pipeline\requirements.txt
```

Without a database:

```powershell
.\pipeline\.venv\Scripts\python.exe pipeline\run.py --data-dir sample_data --no-db
```

With a database (needs `DATABASE_URL` in `backend\.env`):

```powershell
.\pipeline\.venv\Scripts\python.exe pipeline\run.py --data-dir sample_data
```

## Website, run locally

Load the database first with the command above. Node.js 20.19 or newer is needed.

Copy each example file to `.env` and fill it in:

| Example file | Values |
|---|---|
| `backend\.env.example` | `DATABASE_URL`, `GEMINI_API_KEY` (only for chat questions) |
| `frontend\.env.example` | `VITE_API_URL`, the backend address |

Backend:

```powershell
python -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Frontend, in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.
