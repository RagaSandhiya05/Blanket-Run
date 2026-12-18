import boto3
import os

# Connect to local DynamoDB.
dynamodb = boto3.client(
    "dynamodb",
    endpoint_url=os.environ["DYNAMODB_ENDPOINT_URL"],
    region_name="ap-south-1",
    aws_access_key_id="local",
    aws_secret_access_key="local"
)

# Define the three tables.
tables = [
    {
        "TableName": os.environ["BUNDLES_TABLE"],
        "KeySchema": [
            {"AttributeName": "bundleId", "KeyType": "HASH"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "bundleId", "AttributeType": "S"}
        ]
    },
    {
        "TableName": os.environ["CLAIMS_TABLE"],
        "KeySchema": [
            {"AttributeName": "claimId", "KeyType": "HASH"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "claimId", "AttributeType": "S"}
        ]
    },
    {
        "TableName": os.environ["SHELTER_REQUESTS_TABLE"],
        "KeySchema": [
            {"AttributeName": "requestId", "KeyType": "HASH"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "requestId", "AttributeType": "S"}
        ]
    }
]

# Create each table if it does not already exist.
for table in tables:
    table_name = table["TableName"]

    existing_tables = dynamodb.list_tables()["TableNames"]

    if table_name in existing_tables:
        print(f"Already exists: {table_name}")
        continue

    dynamodb.create_table(
        **table,
        BillingMode="PAY_PER_REQUEST"
    )

    print(f"Created successfully: {table_name}")

# Display all available tables.
print("\nLocal DynamoDB tables:")
print(dynamodb.list_tables()["TableNames"])
