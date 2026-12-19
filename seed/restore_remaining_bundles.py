import boto3

d = boto3.client(
    "dynamodb",
    endpoint_url="http://localhost:8000",
    region_name="ap-south-1",
    aws_access_key_id="local",
    aws_secret_access_key="local"
)

test_claims = [
    ("BUNDLE-001", "fa951122-90ae-4cf2-a497-9bb0d634719f"),
    ("BUNDLE-002", "09540b61-3cdc-44b5-b337-abdaeab72973"),
    ("BUNDLE-003", "b74b6ef2-350e-4c26-ae76-15599d7c2810"),
]

operations = []

for bundle_id, claim_id in test_claims:
    operations.append({
        "Update": {
            "TableName": "BlanketRun-Bundles",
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
            "TableName": "BlanketRun-Claims",
            "Key": {"claimId": {"S": claim_id}}
        }
    })

d.transact_write_items(TransactItems=operations)

print("SUCCESS: All remaining sample bundles restored.")
print("All six bundles should now be available.")
