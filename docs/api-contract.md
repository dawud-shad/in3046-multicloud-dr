# API Contract - v1.2

v1.1 (2026-12-21): added REGION environment variable. No response shapes changed.
v1.2 (2026-12-22): added orders endpoints. No existing shapes changed.

Frozen agreement between the FastAPI backend (Denzil), the Route 53 health checks (Dawud),
and the status dashboard (Khalid). Changes require a PR reviewed by all three members.

## Base URL
`https://<domain>` - Route 53 routes to whichever provider is healthy.
FastAPI serves the dashboard statically at `/` in v1, so no CORS configuration is needed.

## Environment variables
| Name | Example | Purpose |
|---|---|---|
| `PROVIDER` | `aws` or `gcp` | Identifies which cloud is serving the request |
| `PORT` | `8000` | Port the service listens on (Cloud Run requires `$PORT`) |
| `DATABASE_URL` | secret | PostgreSQL connection string - never committed, never returned in responses |
| `APP_VERSION` | git SHA | Build identifier, shown in `/info` |
| `REGION` | `eu-west-2` (AWS) / `europe-west2` (GCP) | Deployment region reported in `/info` |

## GET /health
Used by Route 53 health checks. Unauthenticated. Must complete in under 200 ms.

200 OK:
{
  "status": "ok",
  "provider": "aws",
  "db": "connected",
  "timestamp": "2026-12-11T14:00:00Z"
}

503 Service Unavailable (database unreachable):
{
  "status": "unhealthy",
  "provider": "aws",
  "db": "disconnected",
  "timestamp": "2026-12-11T14:00:00Z"
}

Rules: a `SELECT 1` is the maximum work allowed. Route 53 reads only the status
code, so the body exists for humans and tests.

## GET /info
Used by the status dashboard. Unauthenticated.

200 OK:
{
  "status": "ok",
  "provider": "aws",
  "region": "eu-west-2",
  "db": "connected",
  "version": "abc1234",
  "uptime_seconds": 3600,
  "timestamp": "2026-12-11T14:00:00Z"
}

Field rules: `provider` is `aws` or `gcp` only. `region` comes from the REGION
environment variable, injected by Terraform per deployment - never hardcoded.
No credentials, connection strings, internal hosts or stack traces appear in
any response.

## POST /orders
Creates an order. Used by the demo order form.

Request:
{
  "item": "widget",
  "quantity": 3
}

201 Created:
{
  "id": 42,
  "item": "widget",
  "quantity": 3,
  "provider": "aws",
  "created_at": "2026-12-22T14:00:00Z"
}

Validation: `item` is required, non-empty, max 100 characters.
`quantity` is required, integer, > 0. Invalid input returns 422.
The `provider` value comes from the PROVIDER environment variable -
the client never supplies it.

## GET /orders
Returns all orders, newest first. Maximum 100 entries in v1.

200 OK:
[
  {"id": 42, "item": "widget", "quantity": 3, "provider": "aws",
   "created_at": "2026-12-22T14:00:00Z"}
]

The `provider` field is how the front end proves which cloud served each
order, and how the replication demo works after failover.

## Errors
Standard FastAPI shapes: `422` for validation errors, `404` for unknown routes,
`500` for unhandled exceptions. Error bodies must never contain stack traces.

## Auto-generated documentation
FastAPI exposes `/docs` (Swagger UI) and `/openapi.json`. These are the reference
implementation of this contract - if they disagree, the contract wins and the code
is fixed.

## Change policy
Additive fields are fine. Renaming, removing or retyping a field is a breaking
change: it needs a PR, an update to the dashboard, and a version bump here.