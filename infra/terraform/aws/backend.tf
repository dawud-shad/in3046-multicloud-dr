# Remote state. The bucket and table are created once by the bootstrap
# config in ./bootstrap — see README.md. Replace <ACCOUNT_ID> before init.
terraform {
  backend "s3" {
    bucket         = "in3046-tfstate-<ACCOUNT_ID>"
    key            = "aws/terraform.tfstate"
    region         = "eu-west-2"
    dynamodb_table = "in3046-tfstate-lock"
    encrypt        = true
  }
}