# Task Tracker — Module 1

A learning project REST API built with Python and FastAPI.  
Storage: JSON file on disk. No database, no authentication, no deployment required.

---

## Project Structure

```
task-tracker/
├── app/
│   └── main.py          # FastAPI application and route definitions
├── .env.example         # Environment variable template
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Clone or copy the project folder

```bash
# If using git
git clone <your-repo-url>
cd task-tracker
```

### 2. Create and activate a virtual environment

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows PowerShell**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

After installation, lock the exact resolved versions:

```bash
pip freeze > requirements.txt
```

### 4. Create your local environment file

```bash
# macOS / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

Edit `.env` if you need a different port. The default is `8000`.

---

## Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

The `--reload` flag restarts the server automatically when you save a file.  
Stop the server with `Ctrl + C`.

---

## Test the /health endpoint

**macOS / Linux**
```bash
curl -s http://localhost:8000/health | python3 -m json.tool
```

**Windows PowerShell**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/health | ConvertTo-Json
```

Expected response shape:
```json
{
  "status": "ok",
  "timestamp": "2026-07-23T10:00:00.000000+00:00"
}
```

---

## Interactive API docs (Swagger UI)

Open your browser and navigate to:

```
http://localhost:8000/docs
```

FastAPI generates this automatically from your route definitions and Pydantic models.  
The alternative ReDoc interface is available at `http://localhost:8000/redoc`.

---

## Module 1 scope

This skeleton intentionally excludes: CRUD endpoints, authentication, user accounts,
database integration, Docker, cloud deployment, notifications, and real-time updates.
These are addressed in later modules per ADR-001.
