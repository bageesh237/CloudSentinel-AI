output "lambda_function_name" { value = aws_lambda_function.processor.function_name }
output "incident_archive_bucket" { value = aws_s3_bucket.incident_archive.bucket }
output "alerts_topic_arn" { value = aws_sns_topic.alerts.arn }
