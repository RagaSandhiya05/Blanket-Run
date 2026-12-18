import json
import sys
import os

# Add the backend folder to the Python import path.
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)

from list_claims import lambda_handler


def test_list_claims():
    result = lambda_handler({}, None)

    status = result["statusCode"]
    body = json.loads(result["body"])
    claims = body.get("data", [])

    print("Status code:", status)
    print("Claims retrieved:", len(claims))

    if status == 200 and len(claims) <= 10:
        print("PASS: Recent claims retrieved successfully")

        for claim in claims:
            print(
                claim["volunteerName"],
                "| Bundle:",
                claim["bundleId"],
                "| Pickup:",
                claim["pickupTime"]
            )
    else:
        print("FAIL: Claims retrieval failed")
        print("Response:", body)


if __name__ == "__main__":
    test_list_claims()
