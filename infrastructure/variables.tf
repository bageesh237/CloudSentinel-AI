variable "aws_region" { type = string; default = "us-east-1" }
variable "project_name" { type = string; default = "cloudsentinel-ai" }
variable "lambda_package_path" { type = string; default = "lambda.zip" }
variable "enable_api_gateway" { type = bool; default = false }
variable "api_allowed_origins" { type = list(string); default = ["http://localhost:3000"] }
