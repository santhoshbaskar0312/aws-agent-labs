
import boto3

REGION = "eu-west-2"
account_id = boto3.client("sts", region_name=REGION).get_caller_identity()["Account"]
ROLE_ARN = f"arn:aws:iam::{account_id}:role/lab-agent-role"

# Step 1: Create an STS client
sts = boto3.client("sts", region_name=REGION)

# Step 2: Assume the restricted IAM role
response = sts.assume_role(
    RoleArn=ROLE_ARN,
    RoleSessionName="lab-agent-test"
)

# Step 3: Extract temporary credentials
credentials = response["Credentials"]

# Step 4: Create a separate restricted AWS session
restricted_session = boto3.Session(
    aws_access_key_id=credentials["AccessKeyId"],
    aws_secret_access_key=credentials["SecretAccessKey"],
    aws_session_token=credentials["SessionToken"],
    region_name=REGION
)

# Step 5: Verify the new identity
restricted_sts = restricted_session.client("sts")
identity = restricted_sts.get_caller_identity()

print("Role assumed successfully!")
print("Current identity:", identity["Arn"])
print("Credentials expire at:", credentials["Expiration"])

# Step 6: Test ListBucket permission
BUCKET_NAME = "santhosh-aws-agent-labs-lab01"

s3 = restricted_session.client("s3")

print("\nTest 1: List bucket objects")

result = s3.list_objects_v2(Bucket=BUCKET_NAME)

for obj in result.get("Contents", []):
    print("Object:", obj["Key"])

print("PASS: ListBucket is allowed")
# Step 7: Test GetObject permission
print("\nTest 2: Read object")

response = s3.get_object(
    Bucket=BUCKET_NAME,
    Key="sample.txt"
)

content = response["Body"].read().decode("utf-8")

print("File content:")
print(content)

print("PASS: GetObject is allowed")

# Step 8: Test PutObject permission
from botocore.exceptions import ClientError

print("\nTest 3: Upload object")

try:
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key="unauthorized-test.txt",
        Body=b"This upload should be denied."
    )

    print("FAIL: PutObject was unexpectedly allowed")

except ClientError as error:
    error_code = error.response["Error"]["Code"]

    if error_code == "AccessDenied":
        print("PASS: PutObject is denied")
    else:
        raise

    # Step 9: Test DeleteObject permission
print("\nTest 4: Delete object")

try:
    s3.delete_object(
        Bucket=BUCKET_NAME,
        Key="delete-permission-test.txt"
    )

    print("FAIL: DeleteObject was unexpectedly allowed")

except ClientError as error:
    error_code = error.response["Error"]["Code"]

    if error_code == "AccessDenied":
        print("PASS: DeleteObject is denied")
    else:
        raise