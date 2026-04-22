FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

WORKDIR /app

# Install deps first (separate layer — rebuilt only when lockfile changes)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY main.py .
COPY agent/ ./agent/
COPY config/ ./config/
COPY core/ ./core/
COPY tools/ ./tools/
COPY ui/ ./ui/

# Make the tool runnable as `jira` from any directory inside the container
RUN printf '#!/bin/sh\nexec /app/.venv/bin/python /app/main.py "$@"\n' \
    > /usr/local/bin/jira && chmod +x /usr/local/bin/jira

CMD ["jira"]
