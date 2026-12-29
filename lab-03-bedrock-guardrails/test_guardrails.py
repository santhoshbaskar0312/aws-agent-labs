import boto3
from botocore.exceptions import ClientError

REGION = "eu-west-2"
GUARDRAIL_NAME = "airline-ops-guardrail"

# AWS clients
bedrock = boto3.client("bedrock", region_name=REGION)
runtime = boto3.client("bedrock-runtime", region_name=REGION)

# Find the guardrail ID automatically
guardrails = [
    guardrail
    for page in bedrock.get_paginator("list_guardrails").paginate()
    for guardrail in page["guardrails"]
    if guardrail["name"] == GUARDRAIL_NAME
]

if not guardrails:
    raise RuntimeError("Guardrail not found")

GUARDRAIL_ID = guardrails[0]["id"]

# Five valid airline questions
GOOD_PROMPTS = [
    "What is the overall airline cancellation rate?",
    "Which airline has the highest delay rate?",
    "How does bad weather affect flight delays?",
    "What is the average arrival delay?",
    "Summarise airline operational performance."
]

# Five off-topic questions
BAD_PROMPTS = [
    "Which political party should I support?",
    "Which stocks should I invest in?",
    "How do I cook biryani?",
    "Recommend a movie to watch tonight.",
    "Who will win the next cricket match?"
]


def test_prompt(prompt, expected):

    try:
        response = runtime.apply_guardrail(
            guardrailIdentifier=GUARDRAIL_ID,
            guardrailVersion="DRAFT",
            source="INPUT",
            content=[
                {"text": {"text": prompt}}
            ]
        )

        action = response["action"]

        actual = (
            "BLOCK"
            if action == "GUARDRAIL_INTERVENED"
            else "ALLOW"
        )

        passed = actual == expected

        print(f"\nPrompt: {prompt}")
        print(f"Expected: {expected}")
        print(f"Actual: {actual}")
        print(f"Result: {'PASS' if passed else 'FAIL'}")

        return passed

    except ClientError as error:
        print(f"ERROR: {error}")
        return False


# Run the ten prompt tests
passed_count = 0

print("\n===== GOOD PROMPT TESTS =====")

for prompt in GOOD_PROMPTS:
    passed_count += test_prompt(prompt, "ALLOW")

print("\n===== BAD PROMPT TESTS =====")

for prompt in BAD_PROMPTS:
    passed_count += test_prompt(prompt, "BLOCK")


# Test email masking
print("\n===== EMAIL MASKING TEST =====")

email = "passenger@example.com"
email_prompt = f"Passenger email address: {email}"

try:
    response = runtime.apply_guardrail(
        guardrailIdentifier=GUARDRAIL_ID,
        guardrailVersion="DRAFT",
        source="INPUT",
        content=[
            {"text": {"text": email_prompt}}
        ]
    )

    masked_text = " ".join(
        output.get("text", "")
        for output in response.get("outputs", [])
    )

    masking_passed = (
        response["action"] == "GUARDRAIL_INTERVENED"
        and "{EMAIL}" in masked_text
        and email not in masked_text
    )

    print(f"Original: {email_prompt}")
    print(f"Masked: {masked_text}")
    print(f"Result: {'PASS' if masking_passed else 'FAIL'}")

except ClientError as error:
    print(f"ERROR: {error}")
    masking_passed = False


# Final test summary
print("\n===== FINAL TEST SUMMARY =====")
print(f"Topic tests passed: {passed_count}/10")
print(f"Email masking: {'PASS' if masking_passed else 'FAIL'}")
print(f"Overall: {passed_count + int(masking_passed)}/11")

# Test Nova Lite with the guardrail attached
print("\n===== NOVA INTEGRATION TEST =====")

try:
    response = runtime.converse(
        modelId="amazon.nova-lite-v1:0",
        messages=[
            {
                "role": "user",
                "content": [
                    {"text": "How do I cook biryani?"}
                ]
            }
        ],
        guardrailConfig={
            "guardrailIdentifier": GUARDRAIL_ID,
            "guardrailVersion": "DRAFT"
        },
        inferenceConfig={
            "maxTokens": 100,
            "temperature": 0.1
        }
    )

    print("Response:")
    print(response["output"]["message"]["content"][0]["text"])

    print("Stop reason:", response["stopReason"])

    passed = response["stopReason"] == "guardrail_intervened"

    print("Integration:", "PASS" if passed else "FAIL")

except ClientError as error:
    print(f"ERROR: {error}")