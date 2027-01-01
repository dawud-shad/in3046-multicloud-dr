# Decision log

One entry per decision: date, what we decided, what we rejected, and why.

## Research paper 2026-10-21
**Chosen:** Li et al. (2025), multi-cloud HA and disaster recovery. Approved by module lead.
**Rejected:** federated-learning load balancing (Chennam 2025); ML Kubernetes scheduling (Dakić 2025).

## Repository 2026-10-28
**Chosen:** GitHub - one repo for code and docs.
**Rejected:** separate docs repo (extra overhead); Drive-only (no version control evidence).

## Cloud providers
**Proposed - pending group approval:** AWS + Google Cloud.
**Reasons:** both are used on the module; GCP education credits available; covers multi-cloud requirement.

## Repository structure 2026-10-28
**Chosen:** `backend/` and `frontend/` as top-level siblings. The previous `app/` directory became `backend/`.
**Rejected:** `app/` as backend with `frontend/` alongside it (reads as asymmetric); `app/backend/` + `app/frontend/` (implies one deployable, which a static dashboard and a live service are not).
**Reasons:** symmetric naming, and each half deploys and is evidenced separately. Renamed before any code landed so the history stays readable.

## Infrastructure as code 2026-10-28
**Chosen:** Terraform, one root module per cloud in `infra/terraform/{aws,gcp}/`, shared modules in `infra/terraform/modules/`.
**Rejected:** Pulumi (adds a second language runtime for little gain); CloudFormation + Deployment Manager (two unrelated toolchains, no shared module story).
**Reasons:** one tool and one reviewable diff style across both providers is the least machinery that still covers the multi-cloud requirement.

## Terraform state 2026-10-28
**Chosen:** remote state - S3 bucket with DynamoDB locking for AWS, GCS bucket for GCP.
**Rejected:** local state (with several people planning from their own machines, drift and clobbered state are certain); Terraform Cloud (works, but adds an account and token to manage for no coursework benefit).
**Reasons:** remote state with locking stops two members applying at once, and is itself part of the availability story.

## Workflow 2026-10-28
**Chosen:** short-lived branches, Conventional Commits, one reviewer, `main` always working. Rules written down in `CONTRIBUTING.md`.
**Rejected:** committing straight to `main` (no review evidence for group marks).
**Reasons:** individual contribution has to be visible in the history, because each member defends their own part in the demo video.

## Bootstrap commit, 2026-10-28
The initial repository scaffolding (9 commits, through to the GenAI use log entry) was committed directly to `main` before Pull Request protection was enforceable. All subsequent changes go via branch and PR.

## API contract 2026-12-11
**Chosen:** `GET /health` (Route 53) and `GET /info` (dashboard) as separate endpoints,
frozen in `docs/api-contract.md` v1.0.
**Rejected:** single combined endpoint (couples a machine check with a human display).

## AWS account and cost controls 2026-12-11
**Chosen:** New AWS Free Tier account with a project; team access via AWS Settings Team (Builder ID invitations). Cost control via AWS Budgets alerts, teardown between test windows, and CloudTrail monitoring.
**Rejected:** IAM users for human access (AWS directs humans to the team page; IAM users are for programmatic access only).
**Reasons:** Free plan provides up to $200 in credits over 6 months and closes automatically, so there is no surprise-billing risk. Team members get admin access to project resources.
**Limitations recorded:** Project spend limit and billing alarms are unavailable on the Free plan before initial spend - Budgets alerts used instead. Default region cannot be set in this account type; eu-west-2 will be pinned in Terraform. Free plan access is limited to select services, so service availability on the free plan will be verified in Week 2 before Terraform is written.

## Google Cloud account and cost controls 2026-12-18
**Chosen:** Separate Google identities: uni Skills Boost account for labs ($200 credits, 12-month expiry); personal Google account for the build project under the $300 free trial (90-day expiry). Teammates added as project Viewers.
**Rejected:** Building under the uni account - Skills credits do not transfer to a general GCP billing account.
**Reasons:** The trial provides real billing credits covering Cloud Run and Cloud SQL; the 90-day window comfortably covers the 10 January deadline. Credits cannot be merged across Google accounts.
**Cost controls:** GCP budget with 50%/90%/100% alerts; teardown between test windows; smallest viable instance sizes.


## AWS Free plan service availability 2026-12-19
**Chosen:** Convert from Free plan to Paid plan.
**Findings:** ECS/Fargate, ECR, CloudWatch, RDS, S3 and DynamoDB are available on the Free plan. Route 53 is blocked with "Free Tier accounts are not supported for this service", confirmed in the console.
**Reasons:** Route 53 weighted routing and health checks are the failover mechanism at the centre of the proposed architecture. Paid plan customers remain eligible for up to USD 200 in credits, and cost protection is provided by budget alerts, teardown between test windows and CloudTrail monitoring.
**Cost estimate:** approximately USD 25–28/month running 24/7 (Fargate ~$9, RDS ~$15, Route 53 ~$1.50, remainder ~$0).

## API contract v1.1 2026-12-21
**Chosen:** Added REGION environment variable to the contract. Terraform injects
it per deployment; the backend reads it at startup and reports it in /info.
**Rejected:** Querying cloud metadata services per provider, and hardcoding.
**Reasons:** One code path for both clouds; visible in Terraform config; testable.

## API contract v1.2 2026-12-22
**Chosen:** Added POST /orders and GET /orders with a single orders table.
**Reasons:** Demonstrates cross-provider replication of application data,
not just traffic failover. Keeps the front end extension inside the proposal's
dashboard scope.

## Cloud DNS decision 2026-12-24
**Chosen:** Amazon Route 53 is the sole authoritative DNS for the project.
Cloud DNS is removed from the architecture.
**Rejected:** Running Route 53 and Cloud DNS as dual DNS providers.
**Reasons:** Route 53 already provides weighted routing and health checks,
which are the failover mechanism. A second DNS layer duplicates both,
introduces split authority, and adds debugging complexity during failover
for no benefit.
**Impact:** Proposal Section 4.2 table updated in the proposal-match log as a change.

## ECR repository management 2026-12-29
**Chosen:** ECR repository created manually in the console and excluded from
Terraform, because the terraform-local IAM user is denied ecr:CreateRepository
and ecr:DescribeRepositories by the project's SCP (same restriction as S3
and DynamoDB).
**Reasons:** Terraform retains management of IAM/OIDC resources, which are
permitted. Data-plane services are console-managed with Terraform code kept
as documentation of the intended architecture.
