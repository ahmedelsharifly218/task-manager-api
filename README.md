# Task Manager API - ESOF401 Final Assignment

A small Flask REST API used to demonstrate packaging, continuous integration, and monitoring.

## Features

- `GET /health` - application health and project owner label.
- `GET /tasks` - list tasks.
- `POST /tasks` - create a task using JSON such as `{"title":"Prepare the report"}`.
- `DELETE /tasks/<id>` - delete a task.
- `GET /metrics` - Prometheus metrics.
- JSON-formatted application log messages.
- Automated tests with pytest.

## Requirements

Install Docker Desktop and make sure its Linux container engine is running.

## Run the full system

From this directory, run:

```bash
docker compose up --build -d
```

Open the services:

- API health: http://localhost:5000/health
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (user: `admin`, password: `change-this-local-password`)

Stop the system:

```bash
docker compose down
```

## Generate sample traffic

```bash
curl http://localhost:5000/health
curl http://localhost:5000/tasks
curl -X POST http://localhost:5000/tasks -H "Content-Type: application/json" -d '{"title":"Prepare ESOF401 report"}'
curl -X POST http://localhost:5000/tasks -H "Content-Type: application/json" -d '{}'
```

On Windows PowerShell, `curl` may be an alias. Use `curl.exe` or the examples below:

```powershell
Invoke-RestMethod http://localhost:5000/health
Invoke-RestMethod http://localhost:5000/tasks
Invoke-RestMethod -Method Post -Uri http://localhost:5000/tasks -ContentType 'application/json' -Body '{"title":"Prepare ESOF401 report"}'
```

## Run tests locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m pytest -v
```

## CI/CD

GitHub Actions runs the tests and builds a Docker image on pushes and pull requests targeting `main`.

## Monitoring

Prometheus scrapes `/metrics` from the application every five seconds. Grafana is provisioned with Prometheus as its default data source and loads the Task Manager dashboard automatically.

## Before submission

1. Replace `Student Name - Student ID` in `docker-compose.yml` and the dashboard title with your own details.
2. Push this project to a **public** GitHub repository.
3. Confirm that the GitHub Actions workflow succeeds.
4. Run the stack and capture genuine screenshots of the API, successful workflow, Prometheus targets, and Grafana dashboard.
5. Add your own observations and explain the configuration in the report.

Do not commit passwords, tokens, or other secrets.
