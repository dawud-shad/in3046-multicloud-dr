# AWS root module

Terraform root module for the AWS side of the multi-cloud deployment.
Run `terraform` from this directory, never from `infra/terraform/`.

## Contents

| File | Purpose |
| --- | --- |
| `provider.tf` | AWS provider pinned to `eu-west-2`, with default tags |
| `variables.tf` | Region, ECR repository name and behaviour toggles |
| `main.tf` | The ECR repository (the only resource, for now) |
| `outputs.tf` | Repository URL, ARN and name |
| `backend.tf` | Partial S3 backend for remote state - settings come from `backend.tfvars` |
| `backend.tfvars.example` | Commit this; copy it to gitignored `backend.tfvars` and fill in |

Planned later (shared modules in `infra/terraform/modules/`): VPC, compute,
database and the health check that triggers failover.

## One-time setup: remote state

The state bucket and lock table are created by the `bootstrap/` module.
Do this once, before first use:

```sh
cd bootstrap
terraform init
terraform apply -var="state_bucket_name=<unique-name>"   # e.g. in3046-tfstate-<account-id>
terraform output
```

Copy `bucket` and `dynamodb_table` from the outputs into `backend.tfvars`:

```sh
cd ..
cp backend.tfvars.example backend.tfvars   # fill in bucket and dynamodb_table
terraform init -backend-config=backend.tfvars
```

Bootstrap state stays local (gitignored). It exists only to create the
remote state the root module uses.

## Everyday use

```sh
terraform init -backend-config=backend.tfvars
terraform plan
terraform apply
```

Useful overrides: `-var="ecr_repository_name=..."`, `-var="force_delete=true"`
for a teardown window. `force_delete` defaults to `false` so images are not
deleted by accident.

## Notes

- Region is pinned to `eu-west-2` because the free-plan account cannot set a
  default region (see `docs/decisions.md`).
- No credentials, account IDs or `.tfvars` files are committed. Cloud access
  comes from GitHub Actions secrets / your local AWS profile.
- `.terraform.lock.hcl` is tracked so everyone resolves the same provider
  versions.

