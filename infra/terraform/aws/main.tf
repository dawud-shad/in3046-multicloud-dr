# Container registry for the backend image. ECS Fargate and RDS are added in later weeks once the backend image exists.

locals {
  ecr_repository_arn = "arn:aws:ecr:${var.region}:${var.account_id}:repository/${var.project_name}-backend"
}