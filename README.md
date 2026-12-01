# AI Project Management Copilot

A Python-based project management backend built with FastAPI and SQLite. The current milestone provides project and task CRUD foundations, project progress analytics, and a rule-based risk analysis endpoint. AI-powered explanations and recommendations are planned for a later milestone.

## Current capabilities

- Create and retrieve projects
- Create and retrieve tasks associated with a project
- Partially update task fields with status and priority validation
- Calculate project task completion metrics
- Identify overdue tasks, approaching deadlines, and high-priority tasks
- Interactive API documentation through Swagger UI

## Technology stack

- Python 3.12
- FastAPI and Uvicorn
- SQLAlchemy
- SQLite
- Pydantic
- Pytest and HTTPX (test dependencies)

## Project structure

```text
.
├── backend/
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── database.py
│       ├── models.py
│       ├── schemas.py
│       └── services/
│           ├── __init__.py
│           └── risk_engine.py
├── data/
│   └── .gitkeep
├── tests/
│   └── test_api.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Setup

Python 3.12 is recommended.

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Start the API

Run from the repository root:

```bash
python -m uvicorn app.main:app --reload --app-dir backend
```

Open:

- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json

The SQLite database is created at `data/project_management.db` when the application starts.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/projects` | Create a project |
| GET | `/projects` | List projects |
| GET | `/projects/{project_id}` | Retrieve one project |
| POST | `/projects/{project_id}/tasks` | Create a task |
| GET | `/projects/{project_id}/tasks` | List a project's tasks |
| PATCH | `/tasks/{task_id}` | Partially update a task |
| GET | `/projects/{project_id}/analytics` | Project progress metrics |
| GET | `/projects/{project_id}/risks` | Rule-based risk analysis |

### Example: create a project

```json
{
  "name": "Shell Smart PMO",
  "description": "AI-powered project management platform",
  "owner": "Project Manager",
  "start_date": "2026-12-01",
  "target_end_date": "2027-03-31"
}
```

### Example: create a task

Use the project ID returned by the create-project endpoint:

```json
{
  "title": "Complete API integration",
  "description": "Integrate project management APIs",
  "assigned_to": "Developer A",
  "priority": "High",
  "due_date": "2026-12-15"
}
```

### Task values

- Status: `Not Started`, `In Progress`, `Completed`, `Blocked`
- Priority: `Low`, `Medium`, `High`

New tasks default to `Not Started`; projects default to `Planning`.

## Risk engine behavior

The current risk engine uses deterministic business rules, not an AI model:

- An incomplete task with a due date earlier than the current date is flagged as **High** severity (overdue).
- An incomplete task due within the next seven days, including today, is flagged as **Medium** severity (upcoming deadline).
- An incomplete task marked **High** priority receives a **Medium** severity priority flag.
- Completed tasks are excluded from risk analysis.

A task may produce more than one risk record when multiple rules apply. Recommendations are rule-based suggestions and should be reviewed by a project manager.

## Project analytics

The analytics endpoint returns total, completed, pending, in-progress, and blocked task counts, plus completion percentage. Completion percentage is calculated as completed tasks divided by total tasks; an empty project returns 0%.

## Run tests

```bash
python -m pytest -q
```

## Current scope and next steps

This repository represents the working backend foundation. The current implementation does not yet connect to Azure AI Foundry or implement an LLM-based agent. Planned enhancements include richer task lifecycle operations, automated tests, an AI agent for project Q&A and recommendations, and a Streamlit dashboard.

## Security notes

- Do not commit `.env` files, API keys, credentials, or real company/project data.
- The sample project data in this README is fictional.
- SQLite data files are excluded from version control.
