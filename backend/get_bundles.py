import json
import logging
from boto3.dynamodb.conditions import Attr

from db import bundles_table

# Configure logging to help debug backend errors.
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

        # Scan DynamoDB to retrieve the available bundle records.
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
