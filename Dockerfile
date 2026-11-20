FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

# Copy requirements first so Docker caches the dependency layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py ./

# Run as non-root
RUN useradd -m appuser && mkdir -p reports && chown appuser reports
USER appuser

ENTRYPOINT ["python", "main.py"]