terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "6.75.0" }
  }
}

# A pretend AWS on this machine. On a real account you would delete everything in this block except the region.
provider "aws" {
  region                      = "ap-southeast-1"
  access_key                  = "test"
  secret_key                  = "test"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  endpoints {
    s3             = "http://cloud:5000"
    sqs            = "http://cloud:5000"
    secretsmanager = "http://cloud:5000"
  }
}

resource "aws_s3_bucket" "receipts" {
  bucket = "mi-receipts"
}

# all four: no public lists of rights, no public policy, now or later
resource "aws_s3_bucket_public_access_block" "receipts" {
  bucket                  = aws_s3_bucket.receipts.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_sqs_queue" "ocr_failed" {
  name                      = "mi-ocr-failed"
  message_retention_seconds = 1209600 # 14 days, time for a person to look
}

resource "aws_sqs_queue" "ocr" {
  name = "mi-ocr"
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.ocr_failed.arn
    maxReceiveCount     = 5
  })
}

variable "llm_key" {
  type      = string
  sensitive = true
}

resource "aws_secretsmanager_secret" "llm_key" {
  name = "mi/llm-key"
}

# The value still ends up in the state file: keep state in a private, encrypted place, never in Git
resource "aws_secretsmanager_secret_version" "llm_key" {
  secret_id     = aws_secretsmanager_secret.llm_key.id
  secret_string = var.llm_key
}
