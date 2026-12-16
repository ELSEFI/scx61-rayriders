FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RAY_DISABLE_IMPORT_WARNING=1

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc openmpi-bin libopenmpi-dev && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --upgrade pip && python -m pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "tests/test_correctness.py"]
