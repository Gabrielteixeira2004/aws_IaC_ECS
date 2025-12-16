# app/worker/Dockerfile

# 1. Base Image
FROM python:3.12-slim

# 2. Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# 3. Copy Lockfiles (Instead of requirements.txt)
# The build context is the ROOT, so these files are available
COPY pyproject.toml uv.lock ./

# 4. Install Dependencies
# We install ONLY the 'worker' group we defined in pyproject.toml
RUN uv sync --frozen --no-install-project --group worker

# 5. Copy Worker Code
COPY app/worker/main.py .

# 6. Run
CMD ["uv", "run", "--group", "worker", "main.py"]