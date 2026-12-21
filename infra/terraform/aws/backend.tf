# Remote state. The bucket and table are created once by the bootstrap
# config in ./bootstrap — see README.md.
terraform {
  backend "s3" {
    key            = "aws/terraform.tfstate"
    region         = "eu-north-1"
    use_lockfile   = true
    encrypt        = true
  }
}