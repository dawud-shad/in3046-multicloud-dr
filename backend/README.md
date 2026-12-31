# Backend

FastAPI service for the multi-cloud deployment. Exposes the health and info
endpoints defined in `docs/api-contract.md`, and the orders endpoints
(`docs/api-contract.md` v1.2) once implemented.

## Stack

Python 3.12, FastAPI, psycopg (PostgreSQL), pydantic-settings, pytest.

## Structure

| Path | Purpose |
| --- | --- |
| `API/multicloudAPI.py` | FastAPI app: `/health` and `/info` endpoints, settings |
| `API/Database.py` | PostgreSQL access: connection checks, uptime, query execution |
| `UnitTests/` | pytest suite, with database access mocked |
| `Dockerfile` | Container image |
| `docker-compose.yml` | Local API + PostgreSQL stack |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for local environment variables |

## Quick start (Docker Compose)

```sh
cp .env.example .env
docker compose up --build
```
Then:
```sh
curl localhost:8000/health
curl localhost:8000/info
```
`/health` returns HTTP 200 when the database is reachable and 503 when it is
not — Route 53 reads only the status code, so this is the failover signal.
`/info` returns the full contract shape, including provider, region and version.

Stop with `docker compose down`. Add `-v` to also remove the database volume.

## Without Docker
```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export PROVIDER=aws
export PORT=8000
export DATABASE_URL="postgresql://app:password@localhost:5432/appdb"
export APP_VERSION=dev
export REGION=eu-west-2

uvicorn API.multicloudAPI:app --host 0.0.0.0 --port 8000
```
Run from the `backend/` directory so the `API` package imports resolve.

## Tests
```sh
pytest UnitTests -v
```
Database access is mocked, so no live database is needed. The environment
variables above must be set before running, because the app reads them at
import time.

## Environment variables
| Name | Example | Purpose |
| --- | --- | --- |
|`PROVIDER`|`aws`|Which cloud is serving (`aws` or `gcp`)|
|`PORT`|`8000`|Port to listen on. Cloud Run injects it (8080); Fargate sets it in the task definition|
|`DATABASE_URL`|`postgresql://...`|PostgreSQL connection string. Never committed|
|`APP_VERSION`|`dev`|Build identifier reported in `/info`|
|`REGION`|`eu-west-2`|Deployment region reported in `/info`. Injected by Terraform per provider|