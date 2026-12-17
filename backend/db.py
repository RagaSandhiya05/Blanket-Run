import os
import boto3

# Create a DynamoDB resource using the AWS Lambda environment.
# boto3 automatically uses Lambda's assigned AWS credentials.
dynamodb = boto3.resource("dynamodb")

# Read table names from environment variables.
# These names are provided through template.yaml.
BUNDLES_TABLE_NAME = os.environ.get("BUNDLES_TABLE")
CLAIMS_TABLE_NAME = os.environ.get("CLAIMS_TABLE")
SHELTER_REQUESTS_TABLE_NAME = os.environ.get("SHELTER_REQUESTS_TABLE")


# Get the DynamoDB table used to store donated bundles.
bundles_table = dynamodb.Table(BUNDLES_TABLE_NAME)

# Get the DynamoDB table used to store volunteer claims.
claims_table = dynamodb.Table(CLAIMS_TABLE_NAME)

# Get the DynamoDB table used to store shelter requests.
shelter_requests_table = dynamodb.Table(SHELTER_REQUESTS_TABLE_NAME)
