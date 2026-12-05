
FROM python:3.12.8-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_VERSION=2.1.3 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

WORKDIR /app

# Install a fixed Poetry version
RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"

# Copy dependency files
COPY pyproject.toml poetry.lock README.md ./

# Install exact dependencies from poetry.lock
RUN poetry install --only main --no-root --no-interaction

# Copy Python application
COPY app/ ./app/

CMD ["poetry", "run", "python", "-m", "app.main"]

