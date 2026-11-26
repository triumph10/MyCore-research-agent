data "aws_caller_identity" "me" {}

# Where your Docker images live
resource "aws_ecr_repository" "app" {
  name         = var.app_name
  force_delete = true # lets "terraform destroy" work even if images exist

  image_scanning_configuration {
    scan_on_push = true
  }
}

# Where reports are stored. The account ID makes the name globally unique.
resource "aws_s3_bucket" "reports" {
  bucket = "${var.app_name}-reports-${data.aws_caller_identity.me.account_id}"
}

resource "aws_s3_bucket_public_access_block" "reports" {
  bucket                  = aws_s3_bucket.reports.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Where container logs go
resource "aws_cloudwatch_log_group" "app" {
  name              = "/ecs/${var.app_name}"
  retention_in_days = 14
}

# The secret's container only. You'll set the values by hand so they never enter Terraform state.
resource "aws_secretsmanager_secret" "keys" {
  name                    = "${var.app_name}/api-keys"
  recovery_window_in_days = 0 # delete immediately on destroy (fine for learning)
}