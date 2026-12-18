import json
import sys
import os
from concurrent.futures import ThreadPoolExecutor

# Add the backend folder to the Python import path.
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)

from claim_bundle import lambda_handler

# Both volunteers will attempt to claim this available bundle.
BUNDLE_ID = "BUNDLE-003"


def make_claim(volunteer_name):
    event = {
        "pathParameters": {
            "bundleId": BUNDLE_ID
        },
        "body": json.dumps({
            "volunteerName": volunteer_name,
            "pickupTime": "2026-12-19 11:00 AM"
        })
    }

    return lambda_handler(event, None)


if __name__ == "__main__":

    volunteers = ["Volunteer A", "Volunteer B"]

    # Execute both claim requests concurrently.
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(make_claim, volunteers))

    statuses = [result["statusCode"] for result in results]

    for volunteer, result in zip(volunteers, results):
        print(
            volunteer,
            "| HTTP Status:",
            result["statusCode"]
        )

    # Exactly one request must succeed and one must conflict.
    if statuses.count(200) == 1 and statuses.count(409) == 1:
        print("\nPASS: Only one volunteer successfully claimed the bundle.")
    else:
        print("\nFAIL: Unexpected concurrent claim results.")
        print("Statuses:", statuses)
        raise SystemExit(1)

    # Verify the final database state.
    from db import bundles_table, claims_table

    bundle = bundles_table.get_item(
        Key={"bundleId": BUNDLE_ID},
        ConsistentRead=True
    ).get("Item")

    claim_records = claims_table.scan(
        FilterExpression=(
            __import__("boto3").dynamodb.conditions.Attr("bundleId").eq(
                BUNDLE_ID
            )
        )
    ).get("Items", [])

    if (
        bundle
        and bundle.get("status") == "claimed"
        and len(claim_records) == 1
    ):
        print("PASS: Bundle status is claimed.")
        print("PASS: Exactly one claim record exists.")
        print("Winning volunteer:", bundle.get("claimedBy"))
    else:
        print("FAIL: Database verification failed.")
        print("Bundle:", bundle)
        print("Claim records:", claim_records)
        raise SystemExit(1)
