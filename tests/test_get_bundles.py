import json
import sys
import os

# Add the backend folder to the Python import path.
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)

from get_bundles import lambda_handler


def run_test(name, event, expected_status, expected_count):
    result = lambda_handler(event, None)

    status = result["statusCode"]
    body = json.loads(result["body"])
    bundles = body.get("data", [])

    passed = (
        status == expected_status
        and len(bundles) == expected_count
    )

    print(
        f"{'PASS' if passed else 'FAIL'}: {name} "
        f"| Status: {status} | Records: {len(bundles)}"
    )

    if not passed:
        print("Response:", body)


if __name__ == "__main__":

    # Test 1: Retrieve all bundles.
    run_test(
        "Get all bundles",
        {},
        200,
        6
    )

    # Test 2: Filter by available status.
    run_test(
        "Filter by available status",
        {"queryStringParameters": {"status": "available"}},
        200,
        6
    )

    # Test 3: Filter by collection point.
    run_test(
        "Filter by Gandhipuram",
        {"queryStringParameters": {"collectionPoint": "Gandhipuram"}},
        200,
        2
    )

    # Test 4: Combine both filters.
    run_test(
        "Combined status and collection point filters",
        {
            "queryStringParameters": {
                "status": "available",
                "collectionPoint": "Peelamedu"
            }
        },
        200,
        2
    )

    # Test 5: Filter with no matching records.
    run_test(
        "Filter with no matching records",
        {"queryStringParameters": {"status": "unknown"}},
        200,
        0
    )
