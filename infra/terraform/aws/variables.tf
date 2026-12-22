variable "project_name" {
  description = "Project name used to prefix resources"
  type        = string
  default     = "in3046-multicloud-dr"
}

variable "region" {
  description = "AWS region for all resources"
  type        = string
  default     = "eu-west-2"
}

variable "environment" {
  description = "Environment label for tagging"
  type        = string
  default     = "coursework"
}