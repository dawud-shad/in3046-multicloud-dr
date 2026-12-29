# Container registry for the backend image. ECS Fargate and RDS are added in later weeks once the backend image exists.

# The ECR repository is created manually in the AWS console because the terraform-local IAM user is denied ecr:CreateRepository and ecr:DescribeRepositories by the project's service control policy.
# Repository name: in3046-multicloud-dr-backend
# See docs/decisions.md.