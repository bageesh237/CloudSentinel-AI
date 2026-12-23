resource "aws_cloudwatch_event_rule" "cloud_api_activity" {
  name        = "${var.project_name}-cloud-api-activity"
  description = "Reference rule for selected CloudTrail management events."
  event_pattern = jsonencode({
    source        = ["aws.iam", "aws.ec2", "aws.s3", "aws.signin"]
    "detail-type" = ["AWS API Call via CloudTrail"]
  })
}

resource "aws_cloudwatch_event_target" "processor" {
  rule      = aws_cloudwatch_event_rule.cloud_api_activity.name
  target_id = "incident-processor"
  arn       = aws_lambda_function.processor.arn
}

resource "aws_lambda_permission" "eventbridge" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.processor.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.cloud_api_activity.arn
}
