import json
import logging
from decimal import Decimal

from db import claims_table

# Configure logging for backend debugging.
logger = logging.getLogger()
logger.setLevel(logging.INFO)


# Convert DynamoDB Decimal values into JSON-compatible numbers.
def json_serializer(value):
    if isinstance(value, Decimal):
        if value % 1 == 0:
            return int(value)
        return float(value)

    raise TypeError(
        f"Unsupported JSON value: {type(value).__name__}"
    )


# Create a consistent JSON response for the API.
def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body, default=json_serializer)
    }


# Retrieve the latest claims for the Recent Claims dashboard panel.
def lambda_handler(event, context):
    try:
        # Read all claim records from DynamoDB.
        result = claims_table.scan()

        claims = result.get("Items", [])

        # Continue scanning if DynamoDB returns paginated results.
        while "LastEvaluatedKey" in result:
            result = claims_table.scan(
                ExclusiveStartKey=result["LastEvaluatedKey"]
            )
            claims.extend(result.get("Items", []))

        # Display the newest claims first.
        claims.sort(
            key=lambda claim: claim.get("createdAt", ""),
            reverse=True
        )

        # Return the ten most recent claims.
        return response(200, {"data": claims[:10]})

    except Exception:
        logger.exception("Unable to retrieve recent claims")

        return response(
            500,
            {"error": "Unable to retrieve recent claims. Please try again."}
        )
