import boto3

dynamodb = boto3.client(
    "dynamodb",
    endpoint_url="http://localhost:8000",
    region_name="ap-south-1",
    aws_access_key_id="local",
    aws_secret_access_key="local"
)

bundles_table = "BlanketRun-Bundles"
claims_table = "BlanketRun-Claims"

operations = []

test_claims = [
    ("BUNDLE-004", "df574e06-f63a-4908-9963-bf4a182eee97"),
    ("BUNDLE-006", "b393c82e-1186-4918-8807-0e35e592a30a"),
]

for bundle_id, claim_id in test_claims:
    operations.append({
        "Update": {
            "TableName": bundles_table,
            "Key": {"bundleId": {"S": bundle_id}},
            "UpdateExpression": "SET #s = :available REMOVE claimedBy, claimedAt",
            "ConditionExpression": "#s = :claimed",
            "ExpressionAttributeNames": {"#s": "status"},
            "ExpressionAttributeValues": {
                ":available": {"S": "available"},
                ":claimed": {"S": "claimed"}
            }
        }
    })

    operations.append({
        "Delete": {
            "TableName": claims_table,
            "Key": {"claimId": {"S": claim_id}}
        }
    })

dynamodb.transact_write_items(TransactItems=operations)

print("SUCCESS: Two test bundles restored.")
print("BUNDLE-004: available")
print("BUNDLE-006: available")
print("Matching test claim records removed.")
