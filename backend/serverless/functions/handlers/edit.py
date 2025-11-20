import json
import logging
from decimal import Decimal
from typing import Any, Dict, Optional
from datetime import datetime

from common import repositories as db

# Configure logging for Lambda
logging.root.setLevel(logging.INFO)
logger = logging.getLogger(__name__)


def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    raise TypeError


def _response(status_code: int, body: Dict[str, Any], allow_methods: str = "GET,OPTIONS") -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": allow_methods,
            "Access-Control-Allow-Headers": "Content-Type",
        },
        "body": json.dumps(body, default=_json_default),
    }


def get_record(event):
    """Get a single record by PK and SK."""
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_record called with parameters: {params}")
    
    pk = params.get("pk")
    sk = params.get("sk")
    
    if not pk or not sk:
        logger.warning(f"Missing required parameters: pk={pk}, sk={sk}")
        return _response(400, {"error": "Missing required parameters: pk, sk"}, "GET,OPTIONS")
    
    try:
        item = db.get_item_by_keys(pk, sk)
        if not item:
            logger.warning(f"Record not found: pk={pk}, sk={sk}")
            return _response(404, {"error": "Record not found"}, "GET,OPTIONS")
        
        logger.info(f"Record found: pk={pk}, sk={sk}")
        return _response(200, {"item": item}, "GET,OPTIONS")
    except Exception as e:
        logger.exception(f"Error getting record: {e}")
        return _response(500, {"error": "Internal server error", "message": str(e)}, "GET,OPTIONS")


def create_record(event):
    """Create a new record in DynamoDB."""
    try:
        body = json.loads(event.get("body", "{}"))
        logger.info(f"create_record called with body keys: {list(body.keys())}")
        
        # Validate required fields
        pk = body.get("PK")
        sk = body.get("SK")
        entity_type = body.get("EntityType")
        
        if not pk or not sk:
            logger.warning("Missing required fields: PK or SK")
            return _response(400, {"error": "Missing required fields: PK, SK"}, "POST,OPTIONS")
        
        if not entity_type:
            logger.warning("Missing required field: EntityType")
            return _response(400, {"error": "Missing required field: EntityType"}, "POST,OPTIONS")
        
        # Validate entity type
        if entity_type not in ["PRODUCT", "SET", "CARD"]:
            logger.warning(f"Invalid entity type: {entity_type}")
            return _response(400, {"error": f"Invalid entity type: {entity_type}. Must be PRODUCT, SET, or CARD"}, "POST,OPTIONS")
        
        # Check if record already exists
        existing = db.get_item_by_keys(pk, sk)
        if existing:
            logger.warning(f"Record already exists: pk={pk}, sk={sk}")
            return _response(409, {"error": "Record already exists"}, "POST,OPTIONS")
        
        # Create the record
        item = body.copy()
        item["PK"] = pk
        item["SK"] = sk
        item["EntityType"] = entity_type
        
        created_item = db.put_item(item)
        logger.info(f"Record created: pk={pk}, sk={sk}")
        return _response(201, {"item": created_item}, "POST,OPTIONS")
    except json.JSONDecodeError:
        logger.warning("Invalid JSON in request body")
        return _response(400, {"error": "Invalid JSON"}, "POST,OPTIONS")
    except ValueError as exc:
        logger.warning("Validation error creating record: %s", exc)
        return _response(400, {"error": str(exc)}, "POST,OPTIONS")
    except Exception as e:
        logger.exception(f"Error creating record: {e}")
        return _response(500, {"error": "Internal server error", "message": str(e)}, "POST,OPTIONS")


def update_record(event):
    """Update a record in DynamoDB. Handles key mutations by deleting old and creating new."""
    try:
        body = json.loads(event.get("body", "{}"))
        logger.info(f"update_record called with body keys: {list(body.keys())}")
        
        # Get old keys from query params or body
        params = event.get("queryStringParameters") or {}
        old_pk = params.get("oldPk") or body.get("oldPk")
        old_sk = params.get("oldSk") or body.get("oldSk")
        
        # Get new keys from body
        new_pk = body.get("PK")
        new_sk = body.get("SK")
        
        # If old keys not provided, use new keys (no key change)
        if not old_pk:
            old_pk = new_pk
        if not old_sk:
            old_sk = new_sk
        
        if not old_pk or not old_sk:
            logger.warning("Missing required parameters: oldPk, oldSk")
            return _response(400, {"error": "Missing required parameters: oldPk, oldSk"}, "PUT,OPTIONS")
        
        if not new_pk or not new_sk:
            logger.warning("Missing required fields: PK or SK")
            return _response(400, {"error": "Missing required fields: PK, SK"}, "PUT,OPTIONS")
        
        # Get existing record
        existing_item = db.get_item_by_keys(old_pk, old_sk)
        if not existing_item:
            logger.warning(f"Record not found: pk={old_pk}, sk={old_sk}")
            return _response(404, {"error": "Record not found"}, "PUT,OPTIONS")
        
        # Validate entity type if provided
        entity_type = body.get("EntityType") or existing_item.get("EntityType")
        if entity_type and entity_type not in ["PRODUCT", "SET", "CARD"]:
            logger.warning(f"Invalid entity type: {entity_type}")
            return _response(400, {"error": f"Invalid entity type: {entity_type}. Must be PRODUCT, SET, or CARD"}, "PUT,OPTIONS")
        
        # Check if keys changed
        keys_changed = (old_pk != new_pk) or (old_sk != new_sk)
        
        if keys_changed:
            # Check if new key already exists
            existing_new = db.get_item_by_keys(new_pk, new_sk)
            if existing_new:
                logger.warning(f"Record with new key already exists: pk={new_pk}, sk={new_sk}")
                return _response(409, {"error": "Record with new key already exists"}, "PUT,OPTIONS")
            
            # Delete old record and create new one
            logger.info(f"Keys changed, deleting old record and creating new: old_pk={old_pk}, old_sk={old_sk}, new_pk={new_pk}, new_sk={new_sk}")
            db.delete_item(old_pk, old_sk)
            
            # Create new record with updated data
            new_item = existing_item.copy()
            new_item.update(body)
            new_item["PK"] = new_pk
            new_item["SK"] = new_sk
            if entity_type:
                new_item["EntityType"] = entity_type
            
            # Preserve created_at, update updated_at
            if "created_at" not in new_item and "created_at" in existing_item:
                new_item["created_at"] = existing_item["created_at"]
            
            updated_item = db.put_item(new_item)
            logger.info(f"Record updated with key change: new_pk={new_pk}, new_sk={new_sk}")
            return _response(200, {"item": updated_item, "key_changed": True}, "PUT,OPTIONS")
        else:
            # Keys didn't change, use update_item for non-key fields
            # Separate key fields from updateable fields
            updates = {k: v for k, v in body.items() if k not in ["PK", "SK"]}
            
            # Update non-key fields
            if updates:
                updated_item = db.update_item(old_pk, old_sk, updates)
            else:
                # No updates, just return existing
                updated_item = existing_item
            
            logger.info(f"Record updated without key change: pk={old_pk}, sk={old_sk}")
            return _response(200, {"item": updated_item, "key_changed": False}, "PUT,OPTIONS")
    except json.JSONDecodeError:
        logger.warning("Invalid JSON in request body")
        return _response(400, {"error": "Invalid JSON"}, "PUT,OPTIONS")
    except ValueError as exc:
        logger.warning("Validation error updating record: %s", exc)
        return _response(400, {"error": str(exc)}, "PUT,OPTIONS")
    except Exception as e:
        logger.exception(f"Error updating record: {e}")
        return _response(500, {"error": "Internal server error", "message": str(e)}, "PUT,OPTIONS")

