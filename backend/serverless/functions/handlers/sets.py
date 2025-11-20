import json
import logging
from decimal import Decimal
from typing import Any, Dict, Optional

from common import repositories as db

# Configure logging for Lambda
# Lambda already has a root logger configured, ensure it's set to INFO level
logging.root.setLevel(logging.INFO)
logger = logging.getLogger(__name__)


def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    raise TypeError


def _response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
        },
        "body": json.dumps(body, default=_json_default),
    }


def _int(qs: Dict[str, Any], key: str) -> Optional[int]:
    v = qs.get(key)
    if v is None:
        return None
    try:
        return int(v)
    except Exception:
        return None


def list_sets(event):
    params = event.get("queryStringParameters") or {}
    logger.info(f"list_sets called with parameters: {params}")
    year = _int(params, "year")
    brand = params.get("brand")
    product = params.get("product")
    if not year or not brand or not product:
        logger.warning(f"Missing required parameters: year={year}, brand={brand}, product={product}")
        return _response(400, {"error": "Missing required parameters: year, brand, product"})
    limit = _int(params, "limit")
    next_token = None
    if params.get("nextToken"):
        try:
            next_token = json.loads(params["nextToken"])  # client passes serialized LEK
        except Exception as e:
            logger.warning(f"Invalid nextToken format: {params.get('nextToken')}")
            return _response(400, {"error": "Invalid nextToken"})
    logger.info(f"Querying sets: year={year}, brand={brand}, product={product}, limit={limit}, has_next_token={next_token is not None}")
    items, lek = db.query_sets(year, brand, product, limit=limit, next_token=next_token)
    logger.info(f"Query returned {len(items)} items")
    return _response(200, {"items": items, "count": len(items), "nextToken": json.dumps(lek, default=_json_default) if lek else None})


def get_set(event):
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_set called with parameters: {params}")
    year = _int(params, "year")
    brand = params.get("brand")
    product = params.get("product")
    set_name = params.get("set")
    if not year or not brand or not product or not set_name:
        logger.warning(f"Missing required parameters: year={year}, brand={brand}, product={product}, set={set_name}")
        return _response(400, {"error": "Missing required parameters: year, brand, product, set"})
    logger.info(f"Querying set: year={year}, brand={brand}, product={product}, set={set_name}")
    item = db.get_set(year, brand, product, set_name)
    if not item:
        logger.warning(f"Set not found: year={year}, brand={brand}, product={product}, set={set_name}")
        return _response(404, {"error": "Not found"})
    logger.info(f"Set found: year={year}, brand={brand}, product={product}, set={set_name}")
    return _response(200, item)


