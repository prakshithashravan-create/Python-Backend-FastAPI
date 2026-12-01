# AI Project Management Copilot

A Python project-management API built with FastAPI, SQLAlchemy, and SQLite. It combines project/task management, progress analytics, deterministic risk rules, and local LLM-powered project Q&A using Ollama.

## Current capabilities

- Create and retrieve projects
- Create, retrieve, and partially update project tasks
- Calculate project progress and task status metrics
- Flag overdue tasks, approaching deadlines, and high-priority work using deterministic rules
- Generate project summaries and rule-based recommendations
- Ask natural-language questions about project data using a locally running LLM
- Interactive API documentation through Swagger UI

## Technology stack

- Python 3.12
- FastAPI and Uvicorn
- SQLAlchemy and SQLite
- Pydantic
- Ollama with Llama 3.2 3B
- HTTPX
- Pytest

## Project structure

```text
.
├── backend/app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── services/
│       ├── __init__.py
│       ├── ai_agent.py
│       └── risk_engine.py
├── data/
├── tests/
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

### 2. Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Install and prepare Ollama

Install Ollama for Windows from https://ollama.com/download/windows, then download the model:

```powershell
ollama pull llama3.2:3b
```

Ensure Ollama is running locally. The application calls its generation API at `http://localhost:11434/api/generate`.

### 4. Start the API

Run from the repository root:

```powershell
python -m uvicorn app.main:app --reload --app-dir backend
```

Open http://127.0.0.1:8000/docs for Swagger UI.

The SQLite database is created at `data/project_management.db` when the application starts.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/projects` | Create a project |
| GET | `/projects` | List projects |
| GET | `/projects/{project_id}` | Retrieve a project |
| POST | `/projects/{project_id}/tasks` | Create a task |
| GET | `/projects/{project_id}/tasks` | List project tasks |
| PATCH | `/tasks/{task_id}` | Update a task |
| GET | `/projects/{project_id}/analytics` | Project progress metrics |
| GET | `/projects/{project_id}/risks` | Rule-based risk analysis |
| GET | `/projects/{project_id}/ai/summary` | Project summary |
| GET | `/projects/{project_id}/ai/recommendations` | Rule-based recommendations |
| POST | `/projects/{project_id}/ai/chat` | Ask the local LLM about a project |

### Example AI chat request

```json
{
  "question": "Analyse the project tasks, identify delivery risks, and recommend corrective actions."
}
```

Send this body to `POST /projects/{project_id}/ai/chat`.

## Risk engine behavior

The risk engine uses deterministic rules, not an LLM:

- An incomplete task with a due date earlier than today is flagged High severity.
- An incomplete task due within the next seven days is flagged Medium severity.
- An incomplete task marked High priority receives a Medium severity flag.
- Completed tasks are excluded.

A task can produce more than one risk record. Project managers should review recommendations before acting.

## AI behavior and limitations

The chat endpoint sends the selected project's stored metadata and tasks to the local Ollama model. The prompt instructs the model to use only the supplied context and acknowledge missing information. LLM responses can still be inaccurate and should be reviewed; they are decision support, not an authoritative project record.

The deterministic summary and recommendation methods are separate from the generative chat endpoint.

## Run tests

```powershell
python -m pytest -v
```

## Security notes

- Do not commit API keys, credentials, local database files, or confidential project information.
- Ollama runs locally; this project does not require an OpenAI API key for the current LLM integration.
- Use fictional/sample data in a public portfolio repository.
