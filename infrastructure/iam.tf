resource "aws_iam_role" "processor" { name = "${var.project_name}-processor"; assume_role_policy = jsonencode({Version="2012-10-17",Statement=[{Effect="Allow",Principal={Service="lambda.amazonaws.com"},Action="sts:AssumeRole"}]}) }
resource "aws_iam_role_policy_attachment" "basic" { role = aws_iam_role.processor.name; policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole" }

resource "aws_iam_role_policy" "processor_access" {
  name = "${var.project_name}-processor-access"
  role = aws_iam_role.processor.id
  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      { Effect = "Allow", Action = ["s3:PutObject"], Resource = ["${aws_s3_bucket.incident_archive.arn}/incidents/*"] },
      { Effect = "Allow", Action = ["sns:Publish"], Resource = [aws_sns_topic.alerts.arn] }
    ]
  })
}
