# Container registry for the backend image. ECS Fargate and RDS are added
# in later weeks once the backend image exists.
resource "aws_ecr_repository" "backend" {
  name                 = "${var.project_name}-backend"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  # Allows teardown to remove the repository and its images without
  # manual cleanup. Coursework only.
  force_delete = true
}