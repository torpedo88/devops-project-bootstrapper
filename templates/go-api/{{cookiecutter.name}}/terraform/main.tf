terraform {
  required_version = ">= 1.5"

  backend "s3" {
    bucket = "terraform-state"
    key    = "{{ project_name }}/terraform.tfstate"
    region = "us-east-1"
  }
}

# Add cloud resources for {{ project_name }} below.
# Example: RDS, SQS, S3 buckets, IAM roles, etc.
