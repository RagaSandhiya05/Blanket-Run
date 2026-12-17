import json
import logging
import uuid
from datetime import datetime, timezone

from botocore.exceptions import ClientError

from db import bundles_table, claims_table

# Configure logging for backend debugging.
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


# Claim a bundle only if it exists and is still available.
def lambda_handler(event, context):
    try:
        # Read the bundle ID from the API URL.
        path_params = event.get("pathParameters") or {}
        bundle_id = path_params.get("bundleId")

        if not bundle_id:
            return response(400, {"error": "Bundle ID is required."})

        # Read and validate the request body.
        try:
            body = json.loads(event.get("body") or "{}")
        except (json.JSONDecodeError, TypeError):
            return response(400, {"error": "Invalid JSON request body."})

        if not isinstance(body, dict):
            return response(400, {"error": "Request body must be a JSON object."})

        volunteer_name = body.get("volunteerName")
        pickup_time = body.get("pickupTime")

        # Validate the required volunteer details.
        if not isinstance(volunteer_name, str) or not volunteer_name.strip():
            return response(400, {"error": "Volunteer name is required."})

        if not isinstance(pickup_time, str) or not pickup_time.strip():
            return response(400, {"error": "Pickup time is required."})

        # Generate a unique claim ID and UTC timestamp.
        claim_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        try:
            # Atomically update the bundle only when its status is available.
            # This prevents multiple volunteers from claiming the same bundle.
            bundles_table.update_item(
                Key={"bundleId": bundle_id},
                UpdateExpression=(
                    "SET #status = :claimed, "
                    "claimedBy = :volunteer, "
                    "claimedAt = :claimed_at"
                ),
                ConditionExpression="#status = :available",
                ExpressionAttributeNames={
                    "#status": "status"
                },
                ExpressionAttributeValues={
                    ":available": "available",
                    ":claimed": "claimed",
                    ":volunteer": volunteer_name.strip(),
                    ":claimed_at": created_at
                }
            )

        except ClientError as error:
            error_code = error.response["Error"]["Code"]

            # Check whether the bundle exists after a failed condition.
            if error_code == "ConditionalCheckFailedException":
                existing_bundle = bundles_table.get_item(
                    Key={"bundleId": bundle_id},
                    ConsistentRead=True
                )

                # Return 404 when the bundle ID does not exist.
                if "Item" not in existing_bundle:
                    return response(
                        404,
                        {"error": "Bundle not found."}
                    )

                # The bundle exists but is no longer available.
                return response(
                    409,
                    {"error": "This bundle has already been claimed."}
                )

            # Log unexpected DynamoDB errors internally.
            logger.exception("DynamoDB error while claiming bundle")

            return response(
                500,
                {"error": "Unable to claim bundle. Please try again."}
            )

        # Create the claim record only after the bundle update succeeds.
        claim = {
            "claimId": claim_id,
            "bundleId": bundle_id,
            "volunteerName": volunteer_name.strip(),
            "pickupTime": pickup_time.strip(),
            "createdAt": created_at
        }

        claims_table.put_item(Item=claim)

        # Return the successful claim details.
        return response(200, {"data": claim})

    except Exception:
        # Keep internal error details in logs, not in the API response.
        logger.exception("Unexpected error while processing bundle claim")

        return response(
            500,
            {"error": "Something went wrong. Please try again."}
        )
