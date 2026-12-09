"""Lambda handler for the Serverless Resume API."""
import json
import os
import boto3
from boto3.dynamodb.conditions import Key

TABLE_NAME = os.environ.get("TABLE_NAME", "resume-table")
dynamodb = boto3.resource("dynamodb")

ROUTE_TO_SORT_KEY = {
    "/personal": "PERSONAL",
    "/experience": "EXPERIENCE",
    "/education": "EDUCATION",
    "/skills": "SKILLS",
}

def _response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Cache-Control": "no-store"
        },
        "body": json.dumps(payload, default=str)
    }

def lambda_handler(event, context):
    path = event.get("resource") or event.get("path") or ""
    sort_key = ROUTE_TO_SORT_KEY.get(path)
    if not sort_key:
        return _response(404, {"message": "Endpoint not found"})
    try:
        table = dynamodb.Table(TABLE_NAME)
        result = table.get_item(Key={"PK": "RESUME", "SK": sort_key}, ConsistentRead=True)
        item = result.get("Item")
        if not item:
            return _response(404, {"message": f"No resume data found for {sort_key.lower()}"})
        return _response(200, item.get("data", {}))
    except Exception:
        # Keep internal exception details out of public API responses.
        print("DynamoDB read failed for sort key:", sort_key)
        return _response(500, {"message": "Internal server error"})
