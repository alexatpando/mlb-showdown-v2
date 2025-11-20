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


def _int(qs: Dict[str, Any], key: str) -> Optional[int]:
    v = qs.get(key)
    if v is None:
        return None
    try:
        return int(v)
    except Exception:
        return None


def get_products(event):
    """
    Get all products.  Has handling for year, brand, and limit and for request pagination.
    """
    # Extract the query string parameters
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_products called with parameters: {params}")

    # Extract the year to filter on
    year = _int(params, "year")
    if not year:
        logger.warning(f"Missing or invalid year parameter: {params.get('year')}")
        return _response(400, {"error": "Missing or invalid parameter: year"})
    
    # If the query specifies a brand, extract and normalize the brand to filter on
    brand = params.get("brand")
    if brand:
        brand = brand.strip()  # Remove leading/trailing whitespace
        logger.info(f"Brand parameter received: '{params.get('brand')}', normalized: '{brand}'")

    # Extract the limit of results to return per response
    limit = _int(params, "limit")

    # If the call is returning a paginated result, extract the nextToken value
    next_token = None
    if params.get("nextToken"):
        try:
            next_token = json.loads(params["nextToken"])  # client passes serialized LEK
        except Exception as e:
            logger.warning(f"Invalid nextToken format: {params.get('nextToken')}")
            return _response(400, {"error": "Invalid nextToken"})
    
    logger.info(f"Querying products: year={year}, brand={brand}, limit={limit}, has_next_token={next_token is not None}")
    # Input cases of different filter combinations
    items, lek = db.query_products_by_year(year, brand=brand, limit=limit, next_token=next_token)
    logger.info(f"Query returned {len(items)} items")
    return _response(200, {"items": items, "count": len(items), "nextToken": json.dumps(lek, default=_json_default) if lek else None})


def get_product(event):
    """
    Get a single product.
    """

    # Extract the query string parameters
    params = event.get("queryStringParameters") or {}
    logger.info(f"get_product called with parameters: {params}")
    
    # Extract the year to filter on
    year = _int(params, "year")
    if not year:
        logger.warning(f"Missing or invalid year parameter: {params.get('year')}")
        return _response(400, {"error": "Missing or invalid parameter: year"})
    
    # If the query specifies a brand, extract and normalize the brand to filter on
    brand = params.get("brand")
    if brand:
        brand = brand.strip()  # Remove leading/trailing whitespace
        logger.info(f"Brand parameter received: '{params.get('brand')}', normalized: '{brand}'")

    # Extract the product to filter on
    product = params.get("product")
    if product:
        product = product.strip()  # Remove leading/trailing whitespace
    
    if not brand or not product:
        logger.warning(f"Missing required parameters: brand={brand}, product={product}")
        return _response(400, {"error": "Missing required parameters: brand, product"})
    
    logger.info(f"Querying product: year={year}, brand={brand}, product={product}")
    item = db.get_product(year, brand, product)
    if not item:
        logger.warning(f"Product not found: year={year}, brand={brand}, product={product}")
        return _response(404, {"error": "Product not found"})
    
    logger.info(f"Product found: year={year}, brand={brand}, product={product}")
    return _response(200, item)

