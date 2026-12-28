FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY API ./API

EXPOSE 8000

# PORT is injected by the platform (Cloud Run) or set in the task
# definition (Fargate); default 8000 for local use.
CMD ["sh", "-c", "uvicorn API.multicloudAPI:app --host 0.0.0.0 --port ${PORT:-8000}"]