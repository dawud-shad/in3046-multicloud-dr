# AWS account setup evidence - 2026-12-11

- Project created with team sharing via AWS Settings -> Team (Builder ID invitations sent)
- Root MFA enabled; day-to-day access via project team membership
- AWS Budgets alert created (billing alarms unavailable before initial spend on Free plan)
- Project spend limit unavailable on Free plan - mitigated by budget alerts,
  teardown between test windows, and CloudTrail monitoring
- CloudTrail trail created and enabled
- Free plan credits: up to $200 over 6 months (see aws.amazon.com/free)
- Default region not settable in this account type; eu-west-2 will be pinned in Terraform

Screenshots are redacted: no account identifiers, emails or billing figures.