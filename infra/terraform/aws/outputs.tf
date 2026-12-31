output "ecr_repository_url" {
  description = "URL of the ECR repository CI will push images to"
  value       = aws_ecr_repository.backend.repository_url
}

output "ecr_repository_arn" {
  description = "ARN of the ECR repository"
  value       = aws_ecr_repository.backend.arn
}