"""Shared PostgreSQL utilities for Lambda handlers."""
from __future__ import annotations

import json
import logging
import os
from functools import lru_cache
from typing import Any, Dict, Iterable, Optional, Sequence

import boto3
from botocore.exceptions import ClientError
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

logger = logging.getLogger(__name__)

_AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
_SECRET_ARN = os.getenv("DB_SECRET_ARN")
_POOL_MAX_SIZE = int(os.getenv("DB_POOL_MAX_SIZE", "5"))
_POOL_MIN_SIZE = int(os.getenv("DB_POOL_MIN_SIZE", "1"))
_POOL_TIMEOUT = float(os.getenv("DB_POOL_TIMEOUT", "10"))

_pool: Optional[ConnectionPool] = None


def _assert_secret_arn() -> str:
    if not _SECRET_ARN:
        raise RuntimeError("DB_SECRET_ARN environment variable is not set")
    return _SECRET_ARN


@lru_cache(maxsize=1)
def _load_secret() -> Dict[str, Any]:
    logger.info("_load_secret: Starting")
    secret_arn = _assert_secret_arn()
    logger.info(f"_load_secret: Secret ARN: {secret_arn}")
    logger.info("Loading PostgreSQL secret from Secrets Manager")
    logger.info(f"_load_secret: Creating Secrets Manager client for region {_AWS_REGION}")
    import botocore.config
    # Use aggressive timeouts to fail fast if networking is broken
    config = botocore.config.Config(
        connect_timeout=8,
        read_timeout=8,
        retries={'max_attempts': 1}
    )
    client = boto3.client("secretsmanager", region_name=_AWS_REGION, config=config)
    logger.info("_load_secret: Client created, calling get_secret_value with 8s timeout")
    try:
        response = client.get_secret_value(SecretId=secret_arn)
        logger.info("_load_secret: get_secret_value returned successfully")
    except ClientError as exc:
        logger.exception("Failed to load database secret", exc_info=exc)
        raise RuntimeError("Unable to load database credentials") from exc
    except Exception as exc:
        logger.exception(f"_load_secret: Unexpected error calling Secrets Manager: {exc}")
        raise

    logger.info("_load_secret: Processing response")
    secret_string = response.get("SecretString")
    if not secret_string:
        logger.error("_load_secret: SecretString is empty or missing")
        raise RuntimeError("Database secret is empty or missing SecretString")

    logger.info("_load_secret: Parsing JSON")
    try:
        secret_dict = json.loads(secret_string)
        logger.info("_load_secret: JSON parsed successfully")
    except json.JSONDecodeError as exc:
        logger.error(f"_load_secret: JSON decode error: {exc}")
        raise RuntimeError("Database secret is not valid JSON") from exc

    # Normalize secret keys to handle both formats:
    # Format 1: username, password, host, port, dbname
    # Format 2: POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_DATABASE (port optional)
    normalized = {}
    
    # Map POSTGRES_* keys to standard keys
    if "POSTGRES_USER" in secret_dict:
        normalized["username"] = secret_dict["POSTGRES_USER"]
    elif "username" in secret_dict:
        normalized["username"] = secret_dict["username"]
    
    if "POSTGRES_PASSWORD" in secret_dict:
        normalized["password"] = secret_dict["POSTGRES_PASSWORD"]
    elif "password" in secret_dict:
        normalized["password"] = secret_dict["password"]
    
    if "POSTGRES_HOST" in secret_dict:
        normalized["host"] = secret_dict["POSTGRES_HOST"]
    elif "host" in secret_dict:
        normalized["host"] = secret_dict["host"]
    
    if "POSTGRES_DATABASE" in secret_dict:
        normalized["dbname"] = secret_dict["POSTGRES_DATABASE"]
    elif "dbname" in secret_dict:
        normalized["dbname"] = secret_dict["dbname"]
    elif "database" in secret_dict:
        normalized["dbname"] = secret_dict["database"]
    
    # Port is optional, default to 5432 if not provided
    if "POSTGRES_PORT" in secret_dict:
        normalized["port"] = str(secret_dict["POSTGRES_PORT"])
    elif "port" in secret_dict:
        normalized["port"] = str(secret_dict["port"])
    else:
        normalized["port"] = "5432"  # Default PostgreSQL port
        logger.info("Port not specified in secret, using default: 5432")
    
    # Check for required keys
    required_keys = {"username", "password", "host", "dbname"}
    missing = required_keys - set(normalized.keys())
    if missing:
        raise RuntimeError(f"Database secret missing required keys: {', '.join(sorted(missing))}")
    
    # Preserve any additional keys (like "options")
    for key, value in secret_dict.items():
        if key not in normalized and key not in ("POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_HOST", "POSTGRES_DATABASE", "POSTGRES_PORT"):
            normalized[key] = value
    
    logger.info("Successfully loaded and normalized database secret")
    return normalized


def _conninfo() -> str:
    secret = _load_secret()
    user = secret["username"]
    password = secret["password"]
    host = secret["host"]
    port = secret["port"]
    dbname = secret["dbname"]
    options = secret.get("options")

    if options:
        return f"postgresql://{user}:{password}@{host}:{port}/{dbname}?{options}"
    return f"postgresql://{user}:{password}@{host}:{port}/{dbname}"


def _ensure_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        logger.info("_ensure_pool: Pool is None, creating new pool")
        secret = _load_secret()
        logger.info(f"_ensure_pool: Secret loaded, host: {secret.get('host', 'unknown')}")
        conninfo = _conninfo()
        logger.info(
            "Initialising PostgreSQL connection pool",
            extra={
                "min_size": _POOL_MIN_SIZE,
                "max_size": _POOL_MAX_SIZE,
                "timeout": _POOL_TIMEOUT,
                "host": secret.get("host", "unknown"),
                "dbname": secret.get("dbname", "unknown"),
            }
        )
        logger.info(f"_ensure_pool: About to create ConnectionPool with conninfo (host redacted)")
        try:
            # Set min_size to 0 to avoid immediate connection attempts
            logger.info("_ensure_pool: Creating ConnectionPool with min_size=0 to avoid immediate connection")
            _pool = ConnectionPool(
                conninfo=conninfo,
                min_size=0,  # Don't create connections immediately
                max_size=_POOL_MAX_SIZE,
                timeout=_POOL_TIMEOUT,
                kwargs={"autocommit": True, "connect_timeout": 10},
            )
            logger.info("PostgreSQL connection pool created successfully (lazy initialization)")
        except Exception as e:
            logger.exception(f"Failed to create PostgreSQL connection pool: {e}")
            logger.error(f"Connection info host: {secret.get('host', 'unknown')}, dbname: {secret.get('dbname', 'unknown')}")
            raise
    else:
        logger.info("_ensure_pool: Pool already exists, reusing")
    return _pool


def reset_pool():
    """Reset the existing pool (mainly for tests)."""
    global _pool
    if _pool is not None:
        _pool.close()
    _load_secret.cache_clear()
    _pool = None


def fetch_all(query: str, params: Optional[Sequence[Any] | Dict[str, Any]] = None) -> list[Dict[str, Any]]:
    logger.info("fetch_all: Getting connection pool")
    pool = _ensure_pool()
    logger.info("fetch_all: Got pool, requesting connection")
    try:
        with pool.connection() as conn:
            logger.info("fetch_all: Got connection, creating cursor")
            with conn.cursor(row_factory=dict_row) as cur:
                logger.info(f"fetch_all: Executing query: {query[:100]}...")
                cur.execute(query, params or None)
                logger.info("fetch_all: Query executed, fetching results")
                results = list(cur.fetchall())
                logger.info(f"fetch_all: Fetched {len(results)} results")
                return results
    except Exception as e:
        logger.exception(f"fetch_all: Error executing query: {e}")
        raise


def fetch_one(query: str, params: Optional[Sequence[Any] | Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    logger.info("fetch_one: Getting connection pool")
    pool = _ensure_pool()
    logger.info("fetch_one: Got pool, requesting connection")
    try:
        with pool.connection() as conn:
            logger.info("fetch_one: Got connection, creating cursor")
            with conn.cursor(row_factory=dict_row) as cur:
                logger.info(f"fetch_one: Executing query: {query[:100]}...")
                cur.execute(query, params or None)
                logger.info("fetch_one: Query executed, fetching one result")
                result = cur.fetchone()
                logger.info(f"fetch_one: Got result: {result is not None}")
                return result
    except Exception as e:
        logger.exception(f"fetch_one: Error executing query: {e}")
        raise


def execute(query: str, params: Optional[Sequence[Any] | Dict[str, Any]] = None) -> None:
    pool = _ensure_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params or None)


def execute_returning(
    query: str,
    params: Optional[Sequence[Any] | Dict[str, Any]] = None,
) -> list[Dict[str, Any]]:
    pool = _ensure_pool()
    with pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params or None)
            if cur.description:
                return list(cur.fetchall())
            return []


def fetch_scalar(query: str, params: Optional[Sequence[Any] | Dict[str, Any]] = None) -> Optional[Any]:
    row = fetch_one(query, params)
    if not row:
        return None
    return next(iter(row.values())) if row else None

