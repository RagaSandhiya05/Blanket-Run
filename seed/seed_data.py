import boto3
from datetime import datetime, timezone

# Connect to local DynamoDB.
dynamodb = boto3.resource(
    "dynamodb",
    endpoint_url="http://localhost:8000",
    region_name="ap-south-1",
    aws_access_key_id="local",
    aws_secret_access_key="local"
)

# Connect to the application tables.
bundles_table = dynamodb.Table("BlanketRun-Bundles")
shelter_requests_table = dynamodb.Table("BlanketRun-ShelterRequests")

# Generate a common UTC timestamp.
created_at = datetime.now(timezone.utc).isoformat()

# Sample blanket bundles from three collection points.
bundles = [
    {
        "bundleId": "BUNDLE-001",
        "collectionPoint": "Coimbatore Central",
        "itemType": "Blankets",
        "quantity": 25,
        "status": "available"
    },
    {
        "bundleId": "BUNDLE-002",
        "collectionPoint": "Gandhipuram",
        "itemType": "Winter Jackets",
        "quantity": 15,
        "status": "available"
    },
    {
        "bundleId": "BUNDLE-003",
        "collectionPoint": "Peelamedu",
        "itemType": "Blankets",
        "quantity": 30,
        "status": "available"
    },
    {
        "bundleId": "BUNDLE-004",
        "collectionPoint": "Coimbatore Central",
        "itemType": "Bedsheets",
        "quantity": 20,
        "status": "available"
    },
    {
        "bundleId": "BUNDLE-005",
        "collectionPoint": "Gandhipuram",
        "itemType": "Blankets",
        "quantity": 18,
        "status": "available"
    },
    {
        "bundleId": "BUNDLE-006",
        "collectionPoint": "Peelamedu",
        "itemType": "Winter Jackets",
        "quantity": 12,
        "status": "available"
    }
]

# Add timestamps to all bundle records.
for bundle in bundles:
    bundle["createdAt"] = created_at
    bundles_table.put_item(Item=bundle)

# Sample shelter requests.
shelter_requests = [
    {
        "requestId": "REQUEST-001",
        "shelterName": "Hope Children's Shelter",
        "itemType": "Blankets",
        "quantityNeeded": 40,
        "createdAt": created_at
    },
    {
        "requestId": "REQUEST-002",
        "shelterName": "Sunrise Care Home",
        "itemType": "Winter Jackets",
        "quantityNeeded": 25,
        "createdAt": created_at
    }
]

# Save shelter requests.
for request in shelter_requests:
    shelter_requests_table.put_item(Item=request)

print("Seed data inserted successfully!")
print(f"Bundles inserted: {len(bundles)}")
print(f"Shelter requests inserted: {len(shelter_requests)}")
print("Collection points: 3")
