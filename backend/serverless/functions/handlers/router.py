import json
import logging
import os
import traceback
from decimal import Decimal
from handlers import products as products_handler
from handlers import sets as sets_handler
from handlers import cards as cards_handler
from handlers import players as players_handler
from handlers import filter_options as filter_options_handler
from handlers import edit as edit_handler

# Configure logging for Lambda
# Lambda already has a root logger configured, ensure it's set to INFO level
logging.root.setLevel(logging.INFO)
logger = logging.getLogger(__name__)


def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    raise TypeError


def _response(status_code: int, body: dict, allow_methods: str = "GET,OPTIONS") -> dict:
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
def lambda_handler(event, _context):
    path = (event.get("rawPath") or event.get("path") or "/").lower()
    method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod") or "UNKNOWN"

    logger.info(f"Received request: {method} {path}")

    try:
        if path == "/products":
            logger.info(f"Routing to products handler")
            response = products_handler.get_products(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/product":
            logger.info(f"Routing to product handler")
            response = products_handler.get_product(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/sets":
            logger.info(f"Routing to sets handler")
            response = sets_handler.list_sets(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/set":
            logger.info(f"Routing to set handler")
            response = sets_handler.get_set(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/cards":
            logger.info(f"Routing to cards handler")
            response = cards_handler.list_cards(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/card":
            logger.info(f"Routing to card handler")
            response = cards_handler.get_card(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path.startswith("/players/") and path.endswith("/cards"):
            # Expect path /players/{playerName}/cards
            # API Gateway HTTP API provides pathParameters
            logger.info(f"Routing to player cards handler")
            response = players_handler.list_player_cards(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/filter-options/years":
            logger.info(f"Routing to filter options years handler")
            response = filter_options_handler.get_years(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/filter-options/brands":
            logger.info(f"Routing to filter options brands handler")
            response = filter_options_handler.get_brands(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/filter-options/products":
            logger.info(f"Routing to filter options products handler")
            response = filter_options_handler.get_products(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/filter-options/sets":
            logger.info(f"Routing to filter options sets handler")
            response = filter_options_handler.get_sets(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/filter-options/checklist-ids":
            logger.info(f"Routing to filter options checklist IDs handler")
            response = filter_options_handler.get_checklist_ids(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/filter-options/players":
            logger.info(f"Routing to filter options players handler")
            response = filter_options_handler.get_players(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        
        # Edit/Record management routes
        if path == "/record" and method == "GET":
            logger.info(f"Routing to get_record handler")
            response = edit_handler.get_record(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/records" and method == "PUT":
            logger.info(f"Routing to update_record handler")
            response = edit_handler.update_record(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response
        if path == "/records" and method == "POST":
            logger.info(f"Routing to create_record handler")
            response = edit_handler.create_record(event)
            logger.info(f"Response status: {response.get('statusCode')}")
            return response

        logger.warning(f"Route not found: {path} with method {method}")
        return _response(404, {"error": "Route not found", "path": path, "method": method})
    except Exception as e:
        # Catch-all to prevent 500s from surfacing without context
        import traceback
        error_type = type(e).__name__
        error_message = str(e)
        logger.exception(f"Unhandled exception processing request {method} {path}: {error_type}: {error_message}")
        logger.error(f"Full traceback:\n{traceback.format_exc()}")
        
        # Return detailed error in non-production, generic in production
        is_production = os.getenv("ENVIRONMENT", "").lower() in ("prod", "production")
        error_response = {
            "error": "Internal Server Error",
            "message": error_message if not is_production else "An error occurred processing the request",
        }
        if not is_production:
            error_response["error_type"] = error_type
            error_response["traceback"] = traceback.format_exc()
        
        return _response(500, error_response)


