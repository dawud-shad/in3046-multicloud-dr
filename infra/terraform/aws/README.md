# AWS root module

Terraform root module for the AWS side of the multi-cloud deployment.
Run `terraform` from this directory, never from `infra/terraform/`.

## Contents

| File | Purpose |
| --- | --- |
| `provider.tf` | AWS provider pinned to `eu-west-2`, with default tags |
| `variables.tf` | Project name, region and environment |
| `main.tf` | The ECR repository (the only resource, for now) |
| `outputs.tf` | Repository URL and ARN |
| `backend.tf` | Partial S3 backend for remote state - settings come from `backend.config` |
| `backend.config.example` | Committed template; copy it to gitignored `backend.config` and fill in |
| `bootstrap/main.tf` | One-time state bucket setup. Provider, resources and outputs all live here - there is no separate `provider.tf` in this folder |

Planned later (shared modules in `infra/terraform/modules/`): VPC, compute,
database and the health check that triggers failover.

## One-time setup: remote state

State is stored in S3 with native S3 locking (`use_lockfile`). There is no
DynamoDB lock table.

The state bucket was created manually in the AWS console and then imported,
because the `terraform-local` IAM user is denied `s3:CreateBucket` by the
project's service control policy. To recreate from scratch:

```sh
cd bootstrap
terraform init
terraform apply -var="account_id=<ACCOUNT_ID>"
terraform output
```
If apply is denied for the IAM user, create the bucket in the console
instead - region eu-north-1, BucketOwnerEnforced, all public access blocked,
versioning enabled, SSE-S3 encryption - then import it:

```sh
terraform import -var="account_id=<ACCOUNT_ID>" aws_s3_bucket.tfstate in3046-tfstate-<ACCOUNT_ID>
terraform import -var="account_id=<ACCOUNT_ID>" aws_s3_bucket_versioning.tfstate in3046-tfstate-<ACCOUNT_ID>
terraform import -var="account_id=<ACCOUNT_ID>" aws_s3_bucket_public_access_block.tfstate in3046-tfstate-<ACCOUNT_ID>
terraform plan   # expect: No changes
```

Copy state_bucket from the outputs into backend.config:
```sh
cd ..
cp backend.config.example backend.config   # fill in bucket; region is eu-north-1
terraform init -reconfigure -backend-config=backend.config
```
Bootstrap state stays local (gitignored). It exists only to create the
remote state the root module uses.

## Everyday use
```sh
terraform init -backend-config=backend.config
terraform plan
terraform apply
```
Do not apply the ECR repository until the backend image exists to push into it.

## Notes
- Workload resources are pinned to eu-west-2 in provider.tf. The state bucket is in eu-north-1 because the simplified console offers no region
- selector; the backend region is set in backend.config, independently of the provider region.
- No credentials, account IDs or .tfvars files are committed. Cloud access comes from GitHub Actions secrets / your local AWS profile.
- .terraform.lock.hcl is tracked so everyone resolves the same provider versions. Each root module (aws/ and aws/bootstrap/) has its own.
- .terraform/ directories are local caches and are never committed.
- The role ARN goes into the GitHub Actions secret `AWS_DEPLOY_ROLE_ARN`.
- Note that the ECR repository is console-managed, and its URI is supplied to CI via the `ECR_REPOSITORY` Actions variable instead of a Terraform output.
