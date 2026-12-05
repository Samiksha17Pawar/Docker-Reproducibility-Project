# Docker Reproducibility Project

A reproducible three-service data pipeline using Docker Compose, Python, PostgreSQL, Redis, and Poetry.

## Project services

| Service | Image / build | Purpose |
|---|---|---|
| Python app | Built from `Dockerfile` | Connects to PostgreSQL and Redis and processes a sample record |
| PostgreSQL | `postgres:16.6-alpine` | Stores the processed record |
| Redis | `redis:7.4.2-alpine` | Caches the processing status |

The Python base image is pinned to `python:3.12.8-slim`. Poetry is pinned to `2.1.3`. Python runtime dependencies are exact-version pinned in `pyproject.toml`; `poetry.lock` is generated and used during the build/start process.

## 1. Prerequisites

- Docker Desktop installed and running.
- Terminal (macOS) or a shell.
- Internet access for the first image build and dependency download.

Check Docker:

```bash
docker --version
docker compose version
```

## 2. Configure environment variables

From the project root:

```bash
cp .env.example .env
```

For a real deployment, replace the sample database password with a strong private password. Do not commit `.env` to Git.

## 3. Build and start all three services

```bash
docker compose up --build -d
```

The app waits for the PostgreSQL and Redis health checks, then connects to both services, creates a table, inserts/updates a sample record, and caches the pipeline status.

## 4. Verify all containers

```bash
docker compose ps
```

Expected: `reproducibility-app`, `reproducibility-postgres`, and `reproducibility-redis` should be running. PostgreSQL and Redis should show healthy status after their health checks pass.

## 5. Inspect app output

```bash
docker compose logs app
```

Look for messages confirming connections to PostgreSQL and Redis and the completed data-processing task.

## 6. Verify PostgreSQL data

```bash
docker compose exec db psql -U projectuser -d projectdb -c "SELECT * FROM processed_records;"
```

If you changed the database username or database name in `.env`, use those values in the command.

## 7. Verify Redis data

```bash
docker compose exec redis redis-cli GET pipeline_status
docker compose exec redis redis-cli GET latest_processed_record
```

The first command should return `completed`.

## 8. Verify Poetry and locked dependencies

The app startup command runs `poetry lock` and `poetry install`; because the project directory is bind-mounted, the generated `poetry.lock` is also written into the project folder on your Mac.

Check it exists:

```bash
ls -l poetry.lock
```

Inspect installed dependencies:

```bash
docker compose exec app poetry show
```

The Dockerfile also runs Poetry during image build. Keep `pyproject.toml` and `poetry.lock` together when sharing or rebuilding the project.

## 9. Stop the environment

```bash
docker compose down
```

To also delete stored PostgreSQL and Redis data:

```bash
docker compose down -v
```

The second command permanently removes the named data volumes. Use it only when you want a clean reset.

## Troubleshooting

- **Docker command not found / daemon unavailable:** open Docker Desktop and wait until its engine is running.
- **Port 5432 or 6379 is already in use:** stop the local service using that port, or change the host-side port mapping in `docker-compose.yml`.
- **App cannot connect:** run `docker compose ps` and `docker compose logs db redis app`.
- **Poetry lock changes:** after changing dependency versions, rebuild with `docker compose up --build -d`.

## Files submitted

- `docker-compose.yml`
- `Dockerfile`
- `pyproject.toml`
- `poetry.lock` (generated on first app start and retained in the project directory)
- `app/main.py`
- `README.md`
- `REPORT.docx` / `REPORT.md`
- Screenshots captured from the actual running environment
