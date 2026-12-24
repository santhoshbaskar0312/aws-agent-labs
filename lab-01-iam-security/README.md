# Lab 01 — IAM and Security

## 1. Objective

Implement least privilege access for the Airline Ops Assistant using AWS IAM roles, custom policies and temporary security credentials.

## 2. AWS Services Used

- AWS IAM
- Amazon S3
- AWS STS
- AWS CloudTrail
- AWS Budgets

## 3. Environment

- AWS Region: Europe (London) — eu-west-2
- Python and Boto3
- AWS CLI
- Visual Studio Code

## 4. Security Configuration

- Enabled MFA for AWS sign-in.
- Configured a monthly budget of $20.
- Configured an 80% budget alert.
- Used temporary credentials instead of permanent access keys.
- Enabled S3 Block Public Access and server-side encryption.

## 5. Resources Created

| Resource | Name |
|---|---|
| S3 bucket | santhosh-aws-agent-labs-lab01 |
| IAM role | lab-agent-role |
| Inline policy | lab-s3-read-only-policy |
| Sample object | sample.txt |
| Python script | test_iam.py |

Resource tags:

- owner: santhosh
- project: aws-agent-labs

## 6. IAM Implementation

Created a custom trust policy allowing the existing login role to assume the restricted IAM role.

Created an inline permission policy granting:

- s3:ListBucket on the specified bucket.
- s3:GetObject on objects within the specified bucket.

Write and delete permissions were not granted.

Used AWS STS AssumeRole through Boto3 to obtain temporary credentials and create a restricted AWS session.

## 7. Security Test Results

| Operation | Expected Result | Actual Result | Status |
|---|---|---|---|
| AssumeRole | Allowed | Allowed | PASS |
| ListBucket | Allowed | Allowed | PASS |
| GetObject | Allowed | Allowed | PASS |
| PutObject | Denied | AccessDenied | PASS |
| DeleteObject | Denied | AccessDenied | PASS |

All five tests passed.

## 8. CloudTrail Verification

Verified AWS management events through CloudTrail Event history, including S3 bucket creation and STS role assumption.

Confirmed the AssumeRole event associated with the lab-agent-test session.

S3 object-level data events were not enabled to avoid unnecessary logging costs.

## 9. Challenges and Resolutions

- Invalid principal: Replaced the trust policy placeholder with the correct IAM role ARN and removed trailing whitespace.
- STS AccessDenied: Corrected the target role ARN in the Python script.
- CloudTrail filter error: Selected Event name instead of Read-only when searching for AssumeRole events.

## 10. Key Learnings

- IAM users, roles and policies.
- Authentication and authorization.
- Trust policies and permission policies.
- Amazon Resource Names.
- Temporary security credentials.
- Least privilege and implicit deny.
- Positive and negative security testing.
- AWS audit logging and resource tagging.

## 11. Execution

Run the security testing script from the project root after configuring AWS authentication and the target role ARN.

```powershell
python .\lab-01-iam-security\test_iam.py
```

## 12. Resource Cleanup

All temporary AWS resources created for Lab 1 were successfully deleted.

| Resource | Status |
|---|---|
| Sample S3 object | Deleted |
| S3 bucket | Deleted |
| Inline IAM policy | Deleted |
| IAM role | Deleted |
| MFA configuration | Retained |
| AWS monthly budget | Retained |

Cleanup verification:

- S3 HeadBucket returned 404 Not Found.
- IAM GetRole returned NoSuchEntity.

Cleanup status: Completed and verified.

No active AWS resources created specifically for Lab 1 remain. MFA and budget configurations are retained for subsequent labs.

## 13. Conclusion

Successfully implemented and verified least privilege access using AWS IAM, STS and S3. The restricted role can list and read objects in the designated bucket but cannot upload or delete objects under the tested configuration. CloudTrail provides audit visibility into role assumption activities.