# Proposal-to-build consistency log

Checks every promise in the submitted proposal (`docs/proposal/IN3046ProposalDocument.pdf`) against what was built. Proposal section numbers are in brackets.
Any change from the proposal is explained here and in the demo video.

Status: **Done** · **In progress** · **Not started** · **Changed** (built differently, see reason) · **Dropped** (not built, see reason)

| Promise | Status | Evidence | Change + reason |
|---|---|---|---|
| Deploy on two live providers: AWS and Google Cloud (1, 4.1) | In progress | `docs/evidence/2026-12-11-aws-account-setup/`, `docs/evidence/2026-12-18-google-account-setup/` | |
| Same containerised FastAPI service on both providers (1, 4.1, 4.4) | Not started | | |
| Docker for containerisation (4.3) | Not started | | |
| AWS compute: ECS Fargate (4.2) | Not started | | |
| Google Cloud compute: Cloud Run (4.2) | Not started | | |
| AWS database: RDS for PostgreSQL (4.2) | Not started | | |
| Google Cloud database: Cloud SQL for PostgreSQL (4.2) | Not started | | |
| PostgreSQL logical replication keeps the secondary database current (1, 4.4) | Not started | | |
| Route 53 health checks polling a `/health` endpoint (4.2, 4.4) | In progress | `docs/api-contract.md` defines `/health` | |
| Weighted DNS routing across both providers (4.4) | Not started | | |
| Failover triggers automatically after consecutive failed checks (4.4) | Not started | | |
| Cloud DNS for DNS and failover on Google Cloud (4.2) | Changed | |Route 53 acts as the sole authoritative DNS; Cloud DNS removed to avoid split authority. Weighted routing and health checks are provided by Route 53 alone |
| Container registries: ECR and Artifact Registry (4.2) | Not started | | |
| Monitoring: CloudWatch and Cloud Monitoring (4.2) | Not started | | |
| Terraform, one root module per provider (4.3, 4.5) | In progress | `infra/terraform/{aws,gcp}/` laid out | |
| GitHub Actions builds, tests and deploys to both providers on merge (4.3, 4.5) | Not started | | |
| Dashboard reporting health, latency and the active provider (4.1) | In progress | Dashboard skeleton merged to `main`; `docs/evidence/2026-12-14-dashboard-skeleton/` | |
| Fault injection by stopping the primary provider's service (4.5) | Not started | | |
| Measure detection delay, failover time, RTO, throughput drop and recovery latency (1, 4.5) | Not started | | |
| Repeat each scenario to reduce variance (4.5) | Not started | | |
| Compare results with the paper: RTO 3.45 s, throughput drop 9.83%, recovery latency 188.7 ms (4.6) | Not started | | |
| Extension: automated failback to the primary provider (1, 4.7) | Not started | | |
| Extension: cost-aware provider selection (1, 4.7) | Not started | | |
| Intelligence layer omitted from the paper's architecture (4.1) | Done | Stated in proposal | Deliberate scope decision in the proposal |
