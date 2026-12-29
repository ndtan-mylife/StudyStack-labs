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

# TODO task 1: photos of receipts must never become public, even by accident
resource "aws_s3_bucket" "receipts" {
  bucket = "mi-receipts"
}

# TODO task 2: a receipt that fails 5 times goes to a second queue instead of coming back forever
resource "aws_sqs_queue" "ocr" {
  name = "mi-ocr"
}

resource "aws_secretsmanager_secret" "llm_key" {
  name = "mi/llm-key"
}

# TODO task 3: this key is in Git for everyone to read. Take it from a sensitive variable named llm_key
resource "aws_secretsmanager_secret_version" "llm_key" {
  secret_id     = aws_secretsmanager_secret.llm_key.id
  secret_string = "sk-do-not-do-this"
}
