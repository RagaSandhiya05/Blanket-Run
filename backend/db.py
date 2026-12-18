import os
import boto3

# Read the optional local DynamoDB endpoint.
# When this variable is absent, boto3 uses the normal AWS endpoint.
DYNAMODB_ENDPOINT_URL = os.environ.get("DYNAMODB_ENDPOINT_URL")

# Read the AWS region. Use ap-south-1 by default.
AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")

# Create a DynamoDB resource.
# Local testing uses the Docker endpoint and dummy credentials.
# AWS Lambda automatically uses its assigned IAM role credentials.
if DYNAMODB_ENDPOINT_URL:
    dynamodb = boto3.resource(
        "dynamodb",
        endpoint_url=DYNAMODB_ENDPOINT_URL,
        region_name=AWS_REGION,
        aws_access_key_id="local",
        aws_secret_access_key="local"
    )
else:
    dynamodb = boto3.resource(
        "dynamodb",
        region_name=AWS_REGION
    )

# Read table names from environment variables.
BUNDLES_TABLE_NAME = os.environ.get("BUNDLES_TABLE")
CLAIMS_TABLE_NAME = os.environ.get("CLAIMS_TABLE")
SHELTER_REQUESTS_TABLE_NAME = os.environ.get("SHELTER_REQUESTS_TABLE")

# Connect to the three application tables.
bundles_table = dynamodb.Table(BUNDLES_TABLE_NAME)
claims_table = dynamodb.Table(CLAIMS_TABLE_NAME)
shelter_requests_table = dynamodb.Table(SHELTER_REQUESTS_TABLE_NAME)
