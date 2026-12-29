import boto3
from botocore.exceptions import ClientError

# AWS configuration
REGION = "eu-west-2"

client = boto3.client(
    "bedrock-runtime",
    region_name=REGION
)

# Models to compare
MODELS = {
    "Nova Lite": "amazon.nova-lite-v1:0",
    "Claude Haiku 4.5": "eu.anthropic.claude-haiku-4-5-20251001-v1:0"
}

# System instructions
SYSTEM_PROMPT = """
You are an Airline Operations Assistant.
Summarise airline performance reports using only the information provided.
Do not invent statistics.
Keep your responses clear, accurate and concise.
If information is unavailable, say that you do not have enough information.
"""

# Airline report
USER_PROMPT = """
Airline Performance Report:

Total flights: 6,846,916
Completed flights: 6,743,373
On-time rate: 79.44%
Delay rate: 20.56%
Overall cancellation rate: 1.27%
Average arrival delay: 6.63 minutes

The on-time and delay rates are calculated using completed flights.

Summarise this report in three sentences using only the provided statistics.
"""


def test_model(model_name, model_id):

    print("\n" + "=" * 60)
    print(f"Testing model: {model_name}")
    print("=" * 60)

    try:
        response = client.converse(
            modelId=model_id,
            system=[
                {"text": SYSTEM_PROMPT}
            ],
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"text": USER_PROMPT}
                    ]
                }
            ],
            inferenceConfig={
                "maxTokens": 300,
                "temperature": 0.1
            }
        )

        answer = response["output"]["message"]["content"][0]["text"]

        usage = response["usage"]
        latency = response["metrics"]["latencyMs"]

        print("\nGenerated Response:")
        print(answer)

        print("\nPerformance Metrics:")
        print(f"Input tokens: {usage['inputTokens']}")
        print(f"Output tokens: {usage['outputTokens']}")
        print(f"Total tokens: {usage['totalTokens']}")
        print(f"Latency: {latency} ms")

        print("\nStatus: SUCCESS")

    except ClientError as error:
        print(f"\nStatus: FAILED")
        print(f"Error: {error.response['Error']['Code']}")
        print(f"Message: {error.response['Error']['Message']}")


# Test both models
if __name__ == "__main__":
    for model_name, model_id in MODELS.items():
        test_model(model_name, model_id)