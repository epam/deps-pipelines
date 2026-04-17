ARG REPOSITORY_URL
FROM ${REPOSITORY_URL}/base/python:3.11.9-slim

RUN apt-get update \
    && apt-get install --no-install-recommends -y \
        # deps for installing poetry
        curl \
        # deps for building python deps
        build-essential \
        # deps for using opencv
        libgl1-mesa-glx

ENV LD_LIBRARY_PATH="$LD_LIBRARY_PATH:/usr/local/lib" \
    PYTHONUNBUFFERED=1 \
    LC_ALL=C

WORKDIR /app/

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | POETRY_HOME=/opt/poetry python - --version 1.8.3 && \
    cd /usr/local/bin && \
    ln -s /opt/poetry/bin/poetry && \
    poetry config virtualenvs.create false

# Copy poetry.lock* in case it doesn't exist in the repo
COPY ./src/pyproject.toml ./src/poetry.lock* /app/
COPY ./src /app

# Upgrade pip version so cryptography wheel could be installed
RUN pip install pip==24.2 && \
    poetry install --no-interaction --no-ansi --no-root

ENV PYTHONPATH=/app

CMD ["python", "deps_core", "serve"]
