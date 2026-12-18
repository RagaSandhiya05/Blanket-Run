import json
import logging
import uuid
from datetime import datetime, timezone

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


# Validate and save a new shelter request in DynamoDB.
def lambda_handler(event, context):
    try:
        # Read and validate the request body.
        try:
            body = json.loads(event.get("body") or "{}")
        except (json.JSONDecodeError, TypeError):
            return response(400, {"error": "Invalid JSON request body."})

        # Ensure the body is a JSON object.
        if not isinstance(body, dict):
            return response(
                400,
                {"error": "Request body must be a JSON object."}
            )

        shelter_name = body.get("shelterName")
        item_type = body.get("itemType")
        quantity = body.get("quantityNeeded")

        # Validate shelter name.
        if not isinstance(shelter_name, str) or not shelter_name.strip():
            return response(400, {"error": "Shelter name is required."})

        # Validate item type.
        if not isinstance(item_type, str) or not item_type.strip():
            return response(400, {"error": "Item type is required."})

        # Validate quantity as a positive integer.
        # Boolean values are rejected because bool is a subclass of int.
        if type(quantity) is not int or quantity <= 0:
            return response(
                400,
                {"error": "Quantity needed must be a positive integer."}
            )

        # Generate a unique request ID and creation timestamp.
        request = {
            "requestId": str(uuid.uuid4()),
            "shelterName": shelter_name.strip(),
            "itemType": item_type.strip(),
            "quantityNeeded": quantity,
            "createdAt": datetime.now(timezone.utc).isoformat()
        }

        # Save the new request in DynamoDB.
        shelter_requests_table.put_item(Item=request)

        return response(201, {"data": request})

    except Exception:
        logger.exception("Failed to create shelter request")

        return response(
            500,
            {"error": "Unable to create shelter request. Please try again."}
        )
