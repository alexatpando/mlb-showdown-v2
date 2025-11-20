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


def list_cards(event):
    params = event.get("queryStringParameters") or {}
    logger.info(f"list_cards called with parameters: {params}")
    year = _int(params, "year")
    brand = params.get("brand")
    product = params.get("product")
    set_name = params.get("set")
    if not year or not brand or not product or not set_name:
        logger.warning(f"Missing required parameters: year={year}, brand={brand}, product={product}, set={set_name}")
        return _response(400, {"error": "Missing required parameters: year, brand, product, set"})
    limit = _int(params, "limit")
    next_token = None
    if params.get("nextToken"):
        try:
            next_token = json.loads(params["nextToken"])  # client passes serialized LEK
        except Exception as e:
            logger.warning(f"Invalid nextToken format: {params.get('nextToken')}")
            return _response(400, {"error": "Invalid nextToken"})
    logger.info(f"Querying cards: year={year}, brand={brand}, product={product}, set={set_name}, limit={limit}, has_next_token={next_token is not None}")
    items, lek = db.query_cards_in_set(year, brand, product, set_name, limit=limit, next_token=next_token)
    logger.info(f"Query returned {len(items)} items")
    return _response(200, {"items": items, "count": len(items), "nextToken": json.dumps(lek, default=_json_default) if lek else None})


def get_card(event):
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_card called with parameters: {params}")
    year = _int(params, "year")
    brand = params.get("brand")
    product = params.get("product")
    set_name = params.get("set")
    checklist_id = params.get("checklistId")
    if not year or not brand or not product or not set_name or not checklist_id:
        logger.warning(f"Missing required parameters: year={year}, brand={brand}, product={product}, set={set_name}, checklistId={checklist_id}")
        return _response(400, {"error": "Missing required parameters: year, brand, product, set, checklistId"})
    logger.info(f"Querying card: year={year}, brand={brand}, product={product}, set={set_name}, checklistId={checklist_id}")
    items = db.query_card_by_checklist(year, brand, product, set_name, checklist_id)
    if not items:
        logger.warning(f"Card not found: year={year}, brand={brand}, product={product}, set={set_name}, checklistId={checklist_id}")
        return _response(404, {"error": "Not found"})
    logger.info(f"Card found: year={year}, brand={brand}, product={product}, set={set_name}, checklistId={checklist_id}, count={len(items)}")
    return _response(200, {"items": items, "count": len(items)})


