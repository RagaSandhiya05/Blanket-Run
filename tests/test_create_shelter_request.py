import json
import sys
import os

# Add the backend folder to the Python import path.
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)

from create_shelter_request import lambda_handler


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

    # Test 1: Create a valid shelter request.
    valid_event = {
        "body": json.dumps({
            "shelterName": "Green Valley Shelter",
            "itemType": "Blankets",
            "quantityNeeded": 35
        })
    }

    result, body = run_test(
        "Valid shelter request",
        valid_event,
        201
    )

    if result["statusCode"] == 201:
        print("Generated request ID:", body["data"]["requestId"])

    # Test 2: Missing shelter name.
    run_test(
        "Missing shelter name",
        {
            "body": json.dumps({
                "itemType": "Blankets",
                "quantityNeeded": 20
            })
        },
        400
    )

    # Test 3: Missing item type.
    run_test(
        "Missing item type",
        {
            "body": json.dumps({
                "shelterName": "Test Shelter",
                "quantityNeeded": 20
            })
        },
        400
    )

    # Test 4: Missing quantity.
    run_test(
        "Missing quantity",
        {
            "body": json.dumps({
                "shelterName": "Test Shelter",
                "itemType": "Blankets"
            })
        },
        400
    )

    # Test 5: Zero quantity.
    run_test(
        "Zero quantity",
        {
            "body": json.dumps({
                "shelterName": "Test Shelter",
                "itemType": "Blankets",
                "quantityNeeded": 0
            })
        },
        400
    )

    # Test 6: Negative quantity.
    run_test(
        "Negative quantity",
        {
            "body": json.dumps({
                "shelterName": "Test Shelter",
                "itemType": "Blankets",
                "quantityNeeded": -5
            })
        },
        400
    )

    # Test 7: Decimal quantity.
    run_test(
        "Decimal quantity",
        {
            "body": json.dumps({
                "shelterName": "Test Shelter",
                "itemType": "Blankets",
                "quantityNeeded": 2.5
            })
        },
        400
    )

    # Test 8: Boolean quantity.
    run_test(
        "Boolean quantity",
        {
            "body": json.dumps({
                "shelterName": "Test Shelter",
                "itemType": "Blankets",
                "quantityNeeded": True
            })
        },
        400
    )

    # Test 9: Invalid JSON.
    run_test(
        "Invalid JSON body",
        {"body": "{invalid json}"},
        400
    )

    # Test 10: JSON array instead of object.
    run_test(
        "Array request body",
        {"body": "[]"},
        400
    )

    # Test 11: JSON null instead of object.
    run_test(
        "Null request body",
        {"body": "null"},
        400
    )
