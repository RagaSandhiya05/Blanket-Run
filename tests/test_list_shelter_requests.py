import json
import sys
import os

# Add the backend folder to the Python import path.
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)

from list_shelter_requests import lambda_handler


def test_list_shelter_requests():
    result = lambda_handler({}, None)

    status = result["statusCode"]
    body = json.loads(result["body"])
    requests = body.get("data", [])

    print("Status code:", status)
    print("Shelter requests retrieved:", len(requests))

    if status == 200 and len(requests) == 2:
        print("PASS: Shelter requests retrieved successfully")

        for request in requests:
            print(
                request["shelterName"],
                "|",
                request["itemType"],
                "| Quantity:",
                request["quantityNeeded"]
            )
    else:
        print("FAIL: Shelter request retrieval failed")
        print("Response:", body)


if __name__ == "__main__":
    test_list_shelter_requests()
