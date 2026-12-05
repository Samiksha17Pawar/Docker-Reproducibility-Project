# Assignment 8 – Docker-Based Reproducibility

## 1. Aim
To build a reproducible multi-container Python data-processing environment using Docker Compose, PostgreSQL, Redis, and Poetry.

## 2. Objectives
1. Create a Docker Compose configuration with Python, PostgreSQL, and Redis services.
2. Connect the Python application to PostgreSQL and Redis.
3. Use Poetry to manage Python dependencies and generate a lock file.
4. Pin image and dependency versions to improve reproducibility.
5. Verify the services and document the execution process.

## 3. Software and Technologies
- Python 3.12.8
- Docker and Docker Compose
- PostgreSQL 16.6
- Redis 7.4.2
- Poetry 2.1.3
- psycopg 3.2.6
- redis-py 5.2.1

## 4. Project Structure
```text
Docker-Reproducibility-Project/
├── app/
│   ├── __init__.py
│   └── main.py
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── poetry.lock
├── README.md
└── REPORT.docx
```

## 5. Implementation

### Q1. Docker Compose configuration
The `docker-compose.yml` file defines three services: `app`, `db`, and `redis`. The Python app is built using the Dockerfile. PostgreSQL stores processed records, while Redis stores the processing status. Named volumes preserve database and cache data. Health checks ensure that the database and cache are ready before the app starts.

### Q2. Inter-service connectivity
The Python application uses the service names `db` and `redis` as hostnames on Docker Compose's internal network. It connects to PostgreSQL using `psycopg` and to Redis using the `redis` Python package. It creates a table, inserts or updates a sample record, and stores a completion status in Redis.

### Q3. Poetry integration
The `pyproject.toml` file declares the project metadata and exact versions of the Python runtime dependencies. The Dockerfile installs the pinned Poetry version, copies `pyproject.toml`, generates/uses `poetry.lock`, and installs the main dependencies. The app startup command refreshes the lock file if needed and installs from it. The bind mount makes the generated lock file available in the host project folder.

### Q4. Reproducibility strategy
- The Python, PostgreSQL, and Redis image tags are pinned to specific versions.
- Poetry itself is pinned to version 2.1.3.
- Python dependencies use exact version constraints.
- `poetry.lock` records the resolved dependency set after the first run.
- `.env` keeps configuration outside the source code.
- Docker Compose defines the service configuration and network.
- Named volumes retain database and Redis data across container restarts.

## 6. Commands Executed
```bash
cp .env.example .env
docker compose up --build -d
docker compose ps
docker compose logs app
docker compose exec db psql -U projectuser -d projectdb -c "SELECT * FROM processed_records;"
docker compose exec redis redis-cli GET pipeline_status
docker compose exec app poetry show
docker compose down
```

## 7. Expected Result
All three services start successfully. The Python app connects to PostgreSQL and Redis, stores a sample record in PostgreSQL, and saves the pipeline status as `completed` in Redis. The app logs display successful connections and completion of the data-processing task.

## 8. Screenshots to Attach
1. `docker compose up --build -d` showing a successful build/start.
2. `docker compose ps` showing all three services running.
3. `docker compose logs app` showing successful PostgreSQL and Redis connections and data processing.
4. PostgreSQL query output showing the sample record.
5. Redis command output showing `completed`.
6. `ls -l poetry.lock` and `docker compose exec app poetry show` showing Poetry lock/dependencies.

## 9. Conclusion
The practical demonstrates how Docker Compose can run a Python application, PostgreSQL, and Redis as connected services. Poetry manages Python dependencies, while pinned versions, a lock file, environment variables, and named volumes help make the project reproducible and easier to set up on another system.
