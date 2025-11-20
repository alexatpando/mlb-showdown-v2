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


def list_player_cards(event):
    raw_path_params = event.get("pathParameters") or {}
    logger.info(f"list_player_cards called with pathParameters: {raw_path_params}")
    player_name = raw_path_params.get("playerName")
    if not player_name:
        logger.warning(f"Missing path parameter: playerName")
        return _response(400, {"error": "Missing path parameter: playerName"})

    params = event.get("queryStringParameters") or {}
    limit = _int(params, "limit")
    next_token = None
    if params.get("nextToken"):
        try:
            next_token = json.loads(params["nextToken"])
        except Exception:
            logger.warning("Invalid nextToken format: %s", params.get("nextToken"))
            return _response(400, {"error": "Invalid nextToken"})

    logger.info(
        "Querying player cards: playerName=%s, limit=%s, has_next_token=%s",
        player_name,
        limit,
        next_token is not None,
    )
    items, lek = db.query_cards_by_player(player_name, limit=limit, next_token=next_token)
    logger.info("Query returned %s card items for player %s", len(items), player_name)
    return _response(
        200,
        {
            "items": items,
            "count": len(items),
            "nextToken": json.dumps(lek, default=_json_default) if lek else None,
        },
    )


