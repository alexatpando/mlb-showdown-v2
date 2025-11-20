import json
import logging
import os
import traceback
from decimal import Decimal
from typing import Any, Dict, Optional

from common import repositories as db

# Configure logging for Lambda
# Lambda already has a root logger configured, ensure it's set to INFO level
logging.root.setLevel(logging.INFO)
logger = logging.getLogger(__name__)

# Environment detection for error message verbosity
_IS_PRODUCTION = os.getenv("ENVIRONMENT", "").lower() in ("prod", "production")


def _json_default(obj):
    if isinstance(obj, Decimal):
        # Prefer ints when possible to avoid float rounding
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


def _get_error_details(exception: Exception, include_traceback: bool = False) -> Dict[str, Any]:
    """Extract error details for logging and response."""
    error_type = type(exception).__name__
    error_message = str(exception)
    
    details = {
        "error_type": error_type,
        "message": error_message,
    }
    
    # Add traceback in non-production or if explicitly requested
    if include_traceback or not _IS_PRODUCTION:
        details["traceback"] = traceback.format_exc()
    
    # Add hints based on error type/message
    error_str = error_message.lower()
    if "does not exist" in error_str or "relation" in error_str or "schema" in error_str:
        details["hint"] = "Database schema or table may be missing. Check if card_scraper schema exists."
    elif "connection" in error_str or "timeout" in error_str:
        details["hint"] = "Database connection issue. Check connection pool and credentials."
    elif "permission" in error_str or "access" in error_str:
        details["hint"] = "Database permission issue. Check user permissions for card_scraper schema."
    
    return details


def _int(qs: Dict[str, Any], key: str) -> Optional[int]:
    v = qs.get(key)
    if v is None:
        return None
    try:
        return int(v)
    except Exception:
        return None


def get_years(event):
    """Get all distinct years available in the database."""
    logger.info("get_years called")
    try:
        years = db.query_distinct_years()
        logger.info(f"Successfully retrieved {len(years)} distinct years")
        return _response(200, {"items": years, "count": len(years)})
    except Exception as e:
        error_details = _get_error_details(e, include_traceback=True)
        logger.exception(f"Error querying distinct years: {error_details['error_type']}: {error_details['message']}")
        logger.error(f"Full traceback:\n{error_details.get('traceback', 'N/A')}")
        
        # If schema/table doesn't exist, return empty array instead of 500
        error_str = str(e).lower()
        if "does not exist" in error_str or "relation" in error_str or "schema" in error_str:
            logger.warning("Schema or table missing, returning empty array for graceful degradation")
            return _response(200, {"items": [], "count": 0})
        
        # For other errors, return 500 with appropriate detail level
        error_response = {
            "error": "Internal Server Error",
            "message": error_details["message"] if not _IS_PRODUCTION else "An error occurred while fetching years",
        }
        if not _IS_PRODUCTION:
            error_response["error_type"] = error_details["error_type"]
            if "hint" in error_details:
                error_response["hint"] = error_details["hint"]
        
        return _response(500, error_response)


def get_brands(event):
    """Get all distinct brands for a given year."""
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_brands called with parameters: {params}")
    
    year = _int(params, "year")
    if not year:
        logger.warning(f"Missing or invalid year parameter: {params.get('year')}")
        return _response(400, {"error": "Missing or invalid parameter: year"})
    
    try:
        brands = db.query_distinct_brands(year)
        return _response(200, {"items": brands, "count": len(brands)})
    except Exception as e:
        logger.exception(f"Error querying distinct brands: {e}")
        return _response(500, {"error": "Internal Server Error", "message": str(e)})


def get_products(event):
    """Get all distinct products for a given year and brand."""
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_products called with parameters: {params}")
    
    year = _int(params, "year")
    brand = params.get("brand")
    
    if not year:
        logger.warning(f"Missing or invalid year parameter: {params.get('year')}")
        return _response(400, {"error": "Missing or invalid parameter: year"})
    if not brand:
        logger.warning(f"Missing brand parameter")
        return _response(400, {"error": "Missing parameter: brand"})
    
    try:
        products = db.query_distinct_products(year, brand)
        return _response(200, {"items": products, "count": len(products)})
    except Exception as e:
        logger.exception(f"Error querying distinct products: {e}")
        return _response(500, {"error": "Internal Server Error", "message": str(e)})


def get_sets(event):
    """Get all distinct sets for a given year, brand, and product."""
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_sets called with parameters: {params}")
    
    year = _int(params, "year")
    brand = params.get("brand")
    product = params.get("product")
    
    if not year:
        logger.warning(f"Missing or invalid year parameter: {params.get('year')}")
        return _response(400, {"error": "Missing or invalid parameter: year"})
    if not brand:
        logger.warning(f"Missing brand parameter")
        return _response(400, {"error": "Missing parameter: brand"})
    if not product:
        logger.warning(f"Missing product parameter")
        return _response(400, {"error": "Missing parameter: product"})
    
    try:
        sets = db.query_distinct_sets(year, brand, product)
        return _response(200, {"items": sets, "count": len(sets)})
    except Exception as e:
        logger.exception(f"Error querying distinct sets: {e}")
        return _response(500, {"error": "Internal Server Error", "message": str(e)})


def get_checklist_ids(event):
    """Get all distinct checklist IDs for a given year, brand, product, and set."""
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_checklist_ids called with parameters: {params}")
    
    year = _int(params, "year")
    brand = params.get("brand")
    product = params.get("product")
    set_name = params.get("set")
    
    if not year:
        logger.warning(f"Missing or invalid year parameter: {params.get('year')}")
        return _response(400, {"error": "Missing or invalid parameter: year"})
    if not brand:
        logger.warning(f"Missing brand parameter")
        return _response(400, {"error": "Missing parameter: brand"})
    if not product:
        logger.warning(f"Missing product parameter")
        return _response(400, {"error": "Missing parameter: product"})
    if not set_name:
        logger.warning(f"Missing set parameter")
        return _response(400, {"error": "Missing parameter: set"})
    
    try:
        checklist_ids = db.query_distinct_checklist_ids(year, brand, product, set_name)
        return _response(200, {"items": checklist_ids, "count": len(checklist_ids)})
    except Exception as e:
        logger.exception(f"Error querying distinct checklist IDs: {e}")
        return _response(500, {"error": "Internal Server Error", "message": str(e)})


def get_players(event):
    """Get all distinct player names from the database."""
    logger.info("get_players called")
    try:
        players = db.query_distinct_players()
        logger.info(f"Successfully retrieved {len(players)} distinct players")
        return _response(200, {"items": players, "count": len(players)})
    except Exception as e:
        error_details = _get_error_details(e, include_traceback=True)
        logger.exception(f"Error querying distinct players: {error_details['error_type']}: {error_details['message']}")
        logger.error(f"Full traceback:\n{error_details.get('traceback', 'N/A')}")
        
        # If schema/table doesn't exist, return empty array instead of 500
        error_str = str(e).lower()
        if "does not exist" in error_str or "relation" in error_str or "schema" in error_str:
            logger.warning("Schema or table missing, returning empty array for graceful degradation")
            return _response(200, {"items": [], "count": 0})
        
        # For other errors, return 500 with appropriate detail level
        error_response = {
            "error": "Internal Server Error",
            "message": error_details["message"] if not _IS_PRODUCTION else "An error occurred while fetching players",
        }
        if not _IS_PRODUCTION:
            error_response["error_type"] = error_details["error_type"]
            if "hint" in error_details:
                error_response["hint"] = error_details["hint"]
        
        return _response(500, error_response)


