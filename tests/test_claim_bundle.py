import json
import sys
import os

# Add the backend folder to the Python import path.
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)

from claim_bundle import lambda_handler


def run_test(name, event, expected_status):
    result = lambda_handler(event, None)
    status = result["statusCode"]
    body = json.loads(result["body"])

    passed = status == expected_status

    print(
        f"{'PASS' if passed else 'FAIL'}: {name} "
        f"| Expected: {expected_status} | Actual: {status}"
    )

    if not passed:
        print("Response:", body)

    return result, body


if __name__ == "__main__":

    # Test 1: Successfully claim an available bundle.
    valid_event = {
        "pathParameters": {
            "bundleId": "BUNDLE-001"
        },
        "body": json.dumps({
            "volunteerName": "Arun Kumar",
            "pickupTime": "2026-12-19 10:00 AM"
        })
    }

    result, body = run_test(
        "Successful bundle claim",
        valid_event,
        200
    )

    if result["statusCode"] == 200:
        claim = body.get("data", {})
        print("Claim ID:", claim.get("claimId"))

    # Test 2: Attempt to claim the same bundle again.
    run_test(
        "Duplicate bundle claim",
        valid_event,
        409
    )

    # Test 3: Claim a nonexistent bundle.
    missing_event = {
        "pathParameters": {
            "bundleId": "BUNDLE-999"
        },
        "body": json.dumps({
            "volunteerName": "Test Volunteer",
            "pickupTime": "2026-12-19 11:00 AM"
        })
    }

    run_test(
        "Nonexistent bundle",
        missing_event,
        404
    )

    # Test 4: Missing volunteer name.
    missing_name_event = {
        "pathParameters": {
            "bundleId": "BUNDLE-002"
        },
        "body": json.dumps({
            "pickupTime": "2026-12-19 11:00 AM"
        })
    }

    run_test(
        "Missing volunteer name",
        missing_name_event,
        400
    )

    # Test 5: Missing pickup time.
    missing_pickup_event = {
        "pathParameters": {
            "bundleId": "BUNDLE-002"
        },
        "body": json.dumps({
            "volunteerName": "Test Volunteer"
        })
    }

    run_test(
        "Missing pickup time",
        missing_pickup_event,
        400
    )

    # Test 6: Invalid JSON body.
    invalid_json_event = {
        "pathParameters": {
            "bundleId": "BUNDLE-002"
        },
        "body": "{invalid json}"
    }

    run_test(
        "Invalid JSON body",
        invalid_json_event,
        400
    )

    # Test 7: Missing bundle ID.
    missing_id_event = {
        "pathParameters": {},
        "body": json.dumps({
            "volunteerName": "Test Volunteer",
            "pickupTime": "2026-12-19 11:00 AM"
        })
    }

    run_test(
        "Missing bundle ID",
        missing_id_event,
        400
    )
