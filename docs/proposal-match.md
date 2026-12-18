# Proposal-to-build consistency log

Checks every promise in the submitted proposal (`docs/proposal/IN3046ProposalDocument.pdf`) against what was built.
Any change from the proposal is explained here and in the demo video.

Status: **Done** · **In progress** · **Not started** · **Changed** (built differently, see reason) · **Dropped** (not built, see reason)

| # | Promise | Proposal section | Owner | Status | Evidence | Change and reason |
|---|---|---|---|---|---|---|
| 1 | Deploy on two live providers: AWS and Google Cloud | 1, 4.1 | Dawud | Not started | | |
| 2 | Same containerised FastAPI service on both providers | 1, 4.1, 4.4 | Den / Dawud | Not started | | |
| 3 | Docker for containerisation | 4.3 | Den / Dawud | Not started | | |
| 4 | AWS compute: ECS Fargate | 4.2 | Dawud | Not started | | |
| 5 | Google Cloud compute: Cloud Run | 4.2 | Dawud | Not started | | |
| 6 | AWS database: RDS for PostgreSQL | 4.2 | Dawud | Not started | | |
| 7 | Google Cloud database: Cloud SQL for PostgreSQL | 4.2 | Dawud | Not started | | |
| 8 | PostgreSQL logical replication keeps the secondary database current | 1, 4.4 | Dawud / Den | Not started | | |
| 9 | Route 53 health checks polling a `/health` endpoint | 4.2, 4.4 | Dawud / Den | In progress | `docs/api-contract.md` defines `/health` | |
| 10 | Weighted DNS routing across both providers | 4.4 | Dawud | Not started | | |
| 11 | Failover triggers automatically after consecutive failed checks | 4.4 | Dawud | Not started | | |
| 12 | Cloud DNS for DNS and failover on Google Cloud | 4.2 | Dawud | Not started | | To confirm: Route 53 may act as the only DNS |
| 13 | Container registries: ECR and Artifact Registry | 4.2 | Dawud | Not started | | |
| 14 | Monitoring: CloudWatch and Cloud Monitoring | 4.2 | Dawud | Not started | | |
| 15 | Terraform, one root module per provider | 4.3, 4.5 | Dawud | In progress | `infra/terraform/{aws,gcp}/` laid out | |
| 16 | GitHub Actions builds, tests and deploys to both providers on merge | 4.3, 4.5 | Dawud | Not started | | |
| 17 | Dashboard reporting health, latency and the active provider | 4.1 | Khalid | In progress | Dashboard skeleton merged to main; `docs/evidence/2026-12-14-dashboard-skeleton/` | |
| 18 | Fault injection by stopping the primary provider's service | 4.5 | Khalid | Not started | | |
| 19 | Measure detection delay, failover time, RTO, throughput drop and recovery latency | 1, 4.5 | Khalid | Not started | | |
| 20 | Repeat each scenario to reduce variance | 4.5 | Khalid | Not started | | |
| 21 | Compare results with the paper (RTO 3.45 s, throughput drop 9.83%, recovery latency 188.7 ms) | 4.6 | Khalid | Not started | | |
| 22 | Extension: automated failback to the primary provider | 1, 4.7 | Den | Not started | | |
| 23 | Extension: cost-aware provider selection | 1, 4.7 | Den | Not started | | |
| 24 | Intelligence layer omitted from the paper's architecture | 4.1 | All | Done | Stated in proposal | Deliberate scope decision in the proposal |
