resource "aws_s3_bucket" "incident_archive" {
  bucket        = "${var.project_name}-${data.aws_caller_identity.current.account_id}-${var.aws_region}-archive"
  force_destroy = false
}
resource "aws_s3_bucket_public_access_block" "incident_archive" {
  bucket                  = aws_s3_bucket.incident_archive.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_versioning" "incident_archive" {
  bucket = aws_s3_bucket.incident_archive.id
  versioning_configuration { status = "Enabled" }
}
resource "aws_s3_bucket_server_side_encryption_configuration" "incident_archive" {
  bucket = aws_s3_bucket.incident_archive.id
  rule { apply_server_side_encryption_by_default { sse_algorithm = "AES256" } }
}
resource "aws_s3_bucket_policy" "deny_insecure_transport" {
  bucket = aws_s3_bucket.incident_archive.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{ Sid = "DenyInsecureTransport", Effect = "Deny", Principal = "*", Action = "s3:*", Resource = [aws_s3_bucket.incident_archive.arn, "${aws_s3_bucket.incident_archive.arn}/*"], Condition = { Bool = { "aws:SecureTransport" = "false" } } }] })
}
