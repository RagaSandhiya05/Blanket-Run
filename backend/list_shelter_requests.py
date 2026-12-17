import json
import logging

from db import shelter_requests_table

# Configure logging for debugging.
logger = logging.getLogger()
logger.setLevel(logging.INFO)


# Create a consistent JSON response for the API.
def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }


# Retrieve all open shelter requests from DynamoDB.
def lambda_handler(event, context):
    try:
        # Scan the ShelterRequests table.
        # Every stored request is currently considered open.
        result = shelter_requests_table.scan()

        requests = result.get("Items", [])

        # Continue scanning if DynamoDB returns more records.
        while "LastEvaluatedKey" in result:
            result = shelter_requests_table.scan(
                ExclusiveStartKey=result["LastEvaluatedKey"]
            )
            requests.extend(result.get("Items", []))

        return response(200, {"data": requests})

    except Exception:
        # Log detailed errors internally.
        logger.exception("Failed to retrieve shelter requests")

        return response(
            500,
            {"error": "Unable to retrieve shelter requests. Please try again."}
        )
