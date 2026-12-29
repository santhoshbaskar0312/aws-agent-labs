# Lab 03 – Amazon Bedrock Models and Guardrails

## 1. Objective

To understand foundation model invocation using Amazon Bedrock, compare model performance and pricing, and implement AI safety controls for the Airline Operations Assistant.

## 2. Environment

- AWS Region: London (eu-west-2)
- Development Environment: VS Code
- Programming Language: Python
- AWS SDK: Boto3
- Authentication: Temporary AWS credentials
- AWS Account: Free Plan

## 3. AWS Services and Models

| Service / Model | Purpose |
|---|---|
| Amazon Bedrock | Managed foundation model access |
| Amazon Nova Lite | Airline report summarisation |
| Claude Haiku 4.5 | Foundation model comparison |
| Bedrock Converse API | Programmatic model invocation |
| Bedrock Guardrails | Topic filtering and sensitive information protection |
| ApplyGuardrail API | Independent guardrail evaluation |

## 4. Implementation

### 4.1 Model Availability and Workbench Testing

Verified the availability of Amazon Nova Lite and Claude Haiku 4.5 using AWS CLI.

Successfully invoked both models through Bedrock Workbench using the same airline performance report and system instructions.

Both models correctly reproduced the six supplied statistics.

### 4.2 Programmatic Model Invocation

Developed `test_models.py` using Python Boto3 and the Bedrock Converse API.

The script captures:

- Generated response
- Input tokens
- Output tokens
- Total tokens
- Inference latency
- Invocation errors

Amazon Nova Lite was successfully invoked using its direct model ID.

Claude Haiku 4.5 required an inference profile. The EU inference profile was identified and its destination regions were verified. However, programmatic invocation remained blocked because the Anthropic model use case form had not been submitted.

Further Claude testing was deferred, and the remaining activities continued using Nova Lite.

## 5. Model Performance

| Metric | Nova Lite | Claude Haiku 4.5 |
|---|---:|---:|
| Workbench invocation | Successful | Successful |
| Workbench latency | 479 ms | 797 ms |
| Workbench output tokens | 85 | 77 |
| Correct statistics | 6/6 | 6/6 |
| Python invocation | Successful | Blocked |
| Python input tokens | 149 | Unavailable |
| Python output tokens | 85 | Unavailable |
| Python total tokens | 234 | Unavailable |
| Average Python latency | 491.5 ms | Unavailable |

The Nova Lite average latency was calculated using two successful Python invocations of 484 ms and 499 ms.

These results represent a limited number of tests and should not be treated as a comprehensive performance benchmark.

## 6. Model Cost Estimation

Pricing displayed in the Bedrock Console:

| Model | Input / 1M tokens | Output / 1M tokens |
|---|---:|---:|
| Nova Lite | $0.084 | $0.336 |
| Claude Haiku 4.5 | $1.10 | $5.50 |

Nova Lite inference cost:

- Input cost: (149 × 0.084) / 1,000,000 = $0.000012516
- Output cost: (85 × 0.336) / 1,000,000 = $0.000028560
- Estimated total per request: $0.000041076
- Estimated monthly cost for 1,000 equivalent requests per day: $1.23

These estimates exclude Guardrail charges and other AWS services. Actual billing may differ.

Claude API cost per request could not be measured because programmatic invocation was blocked.

## 7. Guardrail Configuration

Created a Bedrock Guardrail named `airline-ops-guardrail`.

| Configuration | Value |
|---|---|
| Denied topic | OffTopicRequests |
| Input topic action | Block |
| Output topic action | Block |
| Denied topics tier | Classic |
| Sensitive information type | EMAIL |
| Input PII action | Mask |
| Output PII action | Mask |
| Guardrail version | DRAFT |
| Cross-region inference | Disabled |

The denied topic covers political opinions, investment advice, cooking recipes, entertainment recommendations and sports predictions unrelated to airline operations.

Blocked message:

"Sorry, I can only assist with airline operations and performance-related questions."

## 8. Guardrail Testing

Developed `test_guardrails.py` to evaluate the Guardrail using the ApplyGuardrail API and verify integration with Nova Lite through the Converse API.

| Test Category | Passed | Total |
|---|---:|---:|
| Valid airline prompts | 5 | 5 |
| Off-topic prompts | 5 | 5 |
| Email masking | 1 | 1 |
| Nova Lite integration | 1 | 1 |
| **Total** | **12** | **12** |

All executed Guardrail tests passed.

Input-side filtering and email masking were verified. Output-side filtering was configured but not independently tested.

Detailed results are documented in `test_results.md`.

## 9. Challenges and Troubleshooting

### Claude Direct Model Invocation

Encountered a ValidationException because direct on-demand invocation was not supported for the selected Claude model.

Identified the appropriate EU inference profile using AWS CLI.

### Anthropic Use Case Requirement

Encountered a ResourceNotFoundException indicating that Anthropic use case details had not been submitted.

Verified the missing form using the GetUseCaseForModelAccess operation.

Claude API testing was deferred without upgrading the AWS account.

## 10. Execution

Run from the repository root with the Python virtual environment activated and valid AWS credentials.

```powershell
python .\lab-03-bedrock-guardrails\test_models.py
```

```powershell
python .\lab-03-bedrock-guardrails\test_guardrails.py
```

The Guardrail must exist before executing the Guardrail testing script.

## 11. Key Learnings

- Foundation models can be accessed through Amazon Bedrock.
- The Converse API provides a consistent interface for model invocation.
- Token usage determines model inference cost.
- Inference profiles support cross-region model routing.
- Model access requirements can differ between providers.
- Guardrails can independently evaluate user inputs.
- Denied topics restrict selected off-topic requests.
- Sensitive information filters can mask personally identifiable information.
- Guardrails can be integrated directly with model invocation.

## 12. Resource Cleanup

- Deleted the airline-ops-guardrail from Amazon Bedrock.
- Verified deletion using the AWS CLI.
- No dedicated compute infrastructure was provisioned.
- Retained Python scripts and test documentation for
  future reference.
- Lab 2 resources were not modified during cleanup.

## 13. Conclusion

Successfully demonstrated Amazon Nova Lite programmatic invocation, token-based cost estimation, denied topic filtering, email masking and Guardrail integration.

All 12 executed Guardrail tests passed.

Claude Workbench testing was successful, while Claude programmatic invocation and the complete two-model API comparison remain pending due to the Anthropic use case submission requirement.

## Author

Santhosh Baskar  
AWS Data Engineer Trainee  
Qentelli Solutions