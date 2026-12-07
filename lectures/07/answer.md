# Lecture 07 answers

## Exercise

<!-- Leave unfinished steps blank. Omit account IDs, emails, tokens, passwords and public app URLs. The STS ARN includes your email. Copy plan excerpts using the redacted command from STEP 3 item 5. -->

- STEP 3 final plan line: `Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 block from `# aws_lambda_function.chat will be created` through the closing brace:

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "<redacted>"
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "<redacted>"
            }
        }

      + ephemeral_storage (known after apply)
      + logging_config (known after apply)
      + tracing_config (known after apply)
    }
```

- STEP 4 final apply line: `Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 `cloudfront_distribution_id`: omitted to keep deployment identifiers private.
- STEP 5 unauthenticated API result: `HTTP/2 401 Unauthorized`
- STEP 5 Lambda logs: AI checked CloudWatch directly after I had trouble with the filter command. At 2026-12-07 07:18:51 UTC, the model was `us.amazon.nova-lite-v1:0`; usage was 271 input and 238 output tokens; REPORT duration was 1,542.58 ms. An earlier call at 07:18:38 UTC used 1 input and 83 output tokens and took 5,188.06 ms.

```text
Using model: us.amazon.nova-lite-v1:0
Bedrock usage: inputTokens=271, outputTokens=238
REPORT Duration: 1542.58 ms
```

- Observations and questions: The login page loaded, I signed in and received an answer, and the unauthenticated API request returned 401. I initially ran `npm ci` from the repository root and got a missing-lockfile error; it succeeded from `simplechat/frontend`. I also had to export the AWS profile in the terminal before Terraform outputs worked. The first browser attempt used the wrong address and showed a DNS error; the CloudFront page then loaded. AI initially gave me a malformed log-filter command, so AI checked CloudWatch directly. The first plan used `Resource = "*" ` for Bedrock; AI narrowed it to the Nova Lite inference profile and its three US destination model ARNs before apply. The corrected plan had no deletions or replacements.

## Homework

<!-- Proceed in order and submit what you complete. -->

- Progress: Basic completed; later levels not started.
- Work performed: Deployed the app with Terraform and tested a signed-in chat and an unauthenticated API request.
- Basic results: The browser loads the UI from CloudFront and S3. Cognito sign-in is limited to the configured email allowlist; self-sign-up is disabled. API Gateway requires a Cognito token and returned 401 without one. Lambda calls Bedrock Nova Lite and writes to CloudWatch Logs. The state list showed the CloudFront/S3 frontend (`aws_cloudfront_distribution.website`, `aws_s3_bucket.website`, and `aws_s3_object.*`), Cognito (`aws_cognito_user_pool.chatbot`, `aws_cognito_user_pool_client.chatbot`, `aws_cognito_user.allowed[0]`), API Gateway (`aws_api_gateway_*`), Lambda/IAM (`aws_lambda_function.chat`, `aws_iam_*`, `aws_lambda_permission.api_gateway`), and logs (`aws_cloudwatch_log_group.chat_lambda`).

  For an example 20,000 calls/month (100 users x 10 questions/day x 20 days), using the observed 271 input and 238 output tokens per call and the course rates ($0.06/M input, $0.24/M output), estimated Nova Lite inference cost is about $1.47/month. This excludes Lambda, API Gateway, CloudFront, S3, and logs; conversation history can increase input tokens.
- Where I used AI and what I verified myself: AI reviewed the plan, narrowed the Bedrock IAM resources, and checked CloudWatch metrics. I checked the account against the portal, signed in, received a chat answer, and confirmed the unauthenticated API request returned 401. I did not personally inspect the CloudWatch log entries.
- Observations and questions: The deployment used the course example usage assumption for the estimate. AWS resources remain deployed and may incur charges until cleanup.

### Implementation

- Change and reason
- Plan differences (final line and changed resources)
- Before/after results for the same question
- Rollback procedure and result

### Advanced 1

- Provider and model
- API details (authentication and request/response format)
- How the API key was provided (omit the key)
- Observed failure and evidence for its cause and fix
- Results (for example Lambda logs)
- Restoration before Advanced 2 (final plan line and `Using model:`)

### Advanced 2

<!-- Redact IDs and emails. Use the redacted STEP 3 command for plan excerpts. -->

- 2-1 criteria set before Green
- 2-1 Green change
- 2-1 final plan lines for alias, canary, switch and rollback
- 2-1 canary counts by version and observed differences
- 2-1 switch or rollback decision and reason
- 2-1 rollback time
- 2-1 drift after changing the alias outside Terraform and how you reconciled it
- 2-2 AI used and prompt
- 2-2 deployment report and decision
- 2-2 canary report and decision
- 2-2 switch report and decision
- 2-2 AI mistakes or rule violations and differences from 2-1

## Cleanup

<!-- Complete and push when done with AWS. If continuing beyond the deadline, record the planned cleanup date and update this section afterward. -->

- Cleanup status (done / scheduled, with date)
- Final `terraform destroy` line
- Final state bucket deletion line (redact the account ID)
