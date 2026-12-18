import json
import logging
from decimal import Decimal

from boto3.dynamodb.conditions import Attr

from db import bundles_table

# Configure logging to help debug backend errors.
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


# Retrieve all bundles and apply optional filters.
def lambda_handler(event, context):
    try:
        # Read optional filters from the request URL.
        query_params = event.get("queryStringParameters") or {}

        status = query_params.get("status")
        collection_point = query_params.get("collectionPoint")

        # Build filters only when the user provides them.
        filters = []

        if status:
            filters.append(Attr("status").eq(status))

        if collection_point:
            filters.append(
                Attr("collectionPoint").eq(collection_point)
            )

        # Scan DynamoDB to retrieve bundle records.
        scan_params = {}

        if filters:
            combined_filter = filters[0]

            for item_filter in filters[1:]:
                combined_filter = combined_filter & item_filter

            scan_params["FilterExpression"] = combined_filter

        result = bundles_table.scan(**scan_params)

        bundles = result.get("Items", [])

        # Continue scanning if DynamoDB returns more records.
        while "LastEvaluatedKey" in result:
            scan_params["ExclusiveStartKey"] = result["LastEvaluatedKey"]
            result = bundles_table.scan(**scan_params)
            bundles.extend(result.get("Items", []))

        return response(200, {"data": bundles})

    except Exception:
        # Log the complete error internally, not to the client.
        logger.exception("Failed to retrieve bundles")

        return response(
            500,
            {"error": "Unable to retrieve bundles. Please try again."}
        )
