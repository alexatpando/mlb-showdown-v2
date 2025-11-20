"""Data access helpers backed by PostgreSQL for card catalog operations."""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import postgres as pg

logger = logging.getLogger(__name__)


# --- Key builders (parity with former DynamoDB design) ---
def pk_year(year: int) -> str:
    return f"YEAR#{year}"


def sk_product(brand: str, product: str) -> str:
    return f"PRODUCT#{brand}#{product}"


def sk_set(brand: str, product: str, set_name: str) -> str:
    return f"PRODUCT#{brand}#{product}#SET#{set_name}"


def sk_card_prefix(brand: str, product: str, set_name: str) -> str:
    return f"PRODUCT#{brand}#{product}#SET#{set_name}#CARD#"


def sk_card_checklist_prefix(brand: str, product: str, set_name: str, checklist_id: str) -> str:
    return f"PRODUCT#{brand}#{product}#SET#{set_name}#CARD#{checklist_id}#"


def gsi2pk_player(player_name: str) -> str:
    return f"PLAYER#{player_name}"


def gsi1pk_brand(brand: str) -> str:
    return f"BRAND#{brand}"


# --- Helpers ---
@dataclass
class ParsedKeys:
    entity: str
    year: int
    brand: Optional[str] = None
    product: Optional[str] = None
    set_name: Optional[str] = None
    checklist_id: Optional[str] = None
    player: Optional[str] = None


_PRODUCT_RE = re.compile(r"^PRODUCT#([^#]+)#([^#]+)$")
_SET_RE = re.compile(r"^PRODUCT#([^#]+)#([^#]+)#SET#([^#]+)$")
_CARD_RE = re.compile(r"^PRODUCT#([^#]+)#([^#]+)#SET#([^#]+)#CARD#([^#]+)(?:#PLAYER#(.+))?$")


def _serialize_ts(value: Any) -> Optional[str]:
    if isinstance(value, datetime):
        return value.isoformat()
    return value


def _normalize(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    return value.strip()


def _parse_pagination(limit: Optional[int], next_token: Optional[Dict[str, Any]]) -> Tuple[Optional[int], Optional[int]]:
    if not limit:
        return None, None
    offset = 0
    if next_token and isinstance(next_token, dict):
        try:
            offset = int(next_token.get("offset", 0))
        except (TypeError, ValueError):
            offset = 0
    return limit, max(offset, 0)


def _build_next_token(limit: Optional[int], offset: Optional[int], fetched: int) -> Optional[Dict[str, Any]]:
    if not limit:
        return None
    if fetched < limit:
        return None
    return {"offset": (offset or 0) + fetched}


def _parse_pk_sk(pk: str, sk: str) -> ParsedKeys:
    if not pk or not pk.startswith("YEAR#"):
        raise ValueError("Invalid PK format")
    try:
        year = int(pk.split("#", 1)[1])
    except (IndexError, ValueError) as exc:
        raise ValueError("Invalid PK year component") from exc

    if not sk:
        raise ValueError("SK is required")

    if "#CARD#" in sk:
        match = _CARD_RE.match(sk)
        if not match:
            raise ValueError("Invalid CARD SK format")
        brand, product, set_name, checklist_id, player = match.groups()
        return ParsedKeys(
            entity="CARD",
            year=year,
            brand=brand,
            product=product,
            set_name=set_name,
            checklist_id=checklist_id,
            player=player,
        )

    if "#SET#" in sk:
        match = _SET_RE.match(sk)
        if not match:
            raise ValueError("Invalid SET SK format")
        brand, product, set_name = match.groups()
        return ParsedKeys(
            entity="SET",
            year=year,
            brand=brand,
            product=product,
            set_name=set_name,
        )

    match = _PRODUCT_RE.match(sk)
    if match:
        brand, product = match.groups()
        return ParsedKeys(
            entity="PRODUCT",
            year=year,
            brand=brand,
            product=product,
        )

    raise ValueError("Unsupported SK pattern")


# --- Internal resolvers ---
def _fetch_year(year: int) -> Optional[Dict[str, Any]]:
    query = """
        SELECT id, year, display_name, total_releases
        FROM card_scraper.years
        WHERE year = %(year)s
    """
    return pg.fetch_one(query, {"year": year})


def _fetch_brand(year: int, brand: str) -> Optional[Dict[str, Any]]:
    query = """
        SELECT b.id, b.year_id, b.brand, b.display_name
        FROM card_scraper.brands b
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s AND lower(b.brand) = lower(%(brand)s)
    """
    return pg.fetch_one(query, {"year": year, "brand": brand})


def _fetch_product(year: int, brand: str, product: str) -> Optional[Dict[str, Any]]:
    query = """
        SELECT p.*, b.id AS brand_id, b.brand, b.display_name AS brand_display_name,
               y.id AS year_id, y.year, y.display_name AS year_display_name
        FROM card_scraper.products p
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
          AND lower(b.brand) = lower(%(brand)s)
          AND lower(p.product) = lower(%(product)s)
    """
    return pg.fetch_one(query, {"year": year, "brand": brand, "product": product})


def _fetch_set(year: int, brand: str, product: str, set_name: str) -> Optional[Dict[str, Any]]:
    query = """
        SELECT s.*, p.id AS product_id, p.product, p.display_name AS product_display_name,
               b.id AS brand_id, b.brand, b.display_name AS brand_display_name,
               y.id AS year_id, y.year, y.display_name AS year_display_name
        FROM card_scraper.sets s
        JOIN card_scraper.products p ON p.id = s.product_id
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
          AND lower(b.brand) = lower(%(brand)s)
          AND lower(p.product) = lower(%(product)s)
          AND lower(s.name) = lower(%(set_name)s)
    """
    return pg.fetch_one(
        query,
        {"year": year, "brand": brand, "product": product, "set_name": set_name},
    )


def _fetch_card(year: int, brand: str, product: str, set_name: str, checklist_id: str) -> Optional[Dict[str, Any]]:
    query = """
        SELECT c.*, s.id AS set_id, s.name AS set_name, s.slug AS set_slug, s.tcdb_sid AS set_tcdb_sid,
               p.id AS product_id, p.product, p.display_name AS product_display_name,
               b.id AS brand_id, b.brand, b.display_name AS brand_display_name,
               y.id AS year_id, y.year, y.display_name AS year_display_name
        FROM card_scraper.cards c
        JOIN card_scraper.sets s ON s.id = c.set_id
        JOIN card_scraper.products p ON p.id = s.product_id
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
          AND lower(b.brand) = lower(%(brand)s)
          AND lower(p.product) = lower(%(product)s)
          AND lower(s.name) = lower(%(set_name)s)
          AND c.checklist_id = %(checklist_id)s
    """
    return pg.fetch_one(
        query,
        {
            "year": year,
            "brand": brand,
            "product": product,
            "set_name": set_name,
            "checklist_id": checklist_id,
        },
    )


def _ensure_year(year: int) -> Dict[str, Any]:
    existing = _fetch_year(year)
    if existing:
        return existing
    rows = pg.execute_returning(
        """
        INSERT INTO card_scraper.years (year, display_name)
        VALUES (%(year)s, %(display_name)s)
        ON CONFLICT (year)
        DO UPDATE SET display_name = EXCLUDED.display_name
        RETURNING id, year, display_name, total_releases
        """,
        {"year": year, "display_name": str(year)},
    )
    return rows[0]


def _ensure_brand_record(year: int, brand: str, display_name: Optional[str] = None) -> Dict[str, Any]:
    year_row = _ensure_year(year)
    rows = pg.execute_returning(
        """
        INSERT INTO card_scraper.brands (year_id, brand, display_name)
        VALUES (%(year_id)s, %(brand)s, %(display_name)s)
        ON CONFLICT (year_id, brand)
        DO UPDATE SET display_name = EXCLUDED.display_name
        RETURNING id, year_id, brand, display_name
        """,
        {
            "year_id": year_row["id"],
            "brand": brand,
            "display_name": display_name or brand,
        },
    )
    return rows[0]


def _ensure_product_record(
    year: int,
    brand: str,
    product: str,
    *,
    display_name: Optional[str] = None,
    slug: Optional[str] = None,
    tcdb_sid: Optional[str] = None,
    brand_row: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if not tcdb_sid:
        raise ValueError("tcdb_sid is required for product records")
    brand_row = brand_row or _ensure_brand_record(year, brand)
    rows = pg.execute_returning(
        """
        INSERT INTO card_scraper.products (brand_id, product, display_name, slug, tcdb_sid)
        VALUES (%(brand_id)s, %(product)s, %(display_name)s, %(slug)s, %(tcdb_sid)s)
        ON CONFLICT (brand_id, product)
        DO UPDATE SET display_name = EXCLUDED.display_name,
                      slug = EXCLUDED.slug,
                      tcdb_sid = EXCLUDED.tcdb_sid
        RETURNING *
        """,
        {
            "brand_id": brand_row["id"],
            "product": product,
            "display_name": display_name or product,
            "slug": slug or product.lower().replace(" ", "-"),
            "tcdb_sid": tcdb_sid,
        },
    )
    return rows[0]


def _ensure_set_record(
    year: int,
    brand: str,
    product: str,
    set_name: str,
    *,
    display_name: Optional[str] = None,
    slug: Optional[str] = None,
    tcdb_sid: Optional[str] = None,
    set_card_count: Optional[int] = None,
    release_date: Optional[str] = None,
    parallels: Optional[Any] = None,
) -> Dict[str, Any]:
    if not tcdb_sid:
        raise ValueError("tcdb_sid is required for set records")
    product_row = _fetch_product(year, brand, product)
    if not product_row:
        raise ValueError("Product must exist before creating a set")

    rows = pg.execute_returning(
        """
        INSERT INTO card_scraper.sets (product_id, name, display_name, slug, tcdb_sid, set_card_count, release_date, parallels)
        VALUES (%(product_id)s, %(name)s, %(display_name)s, %(slug)s, %(tcdb_sid)s, %(set_card_count)s, %(release_date)s, %(parallels)s)
        ON CONFLICT (product_id, name)
        DO UPDATE SET display_name = EXCLUDED.display_name,
                      slug = EXCLUDED.slug,
                      tcdb_sid = EXCLUDED.tcdb_sid,
                      set_card_count = EXCLUDED.set_card_count,
                      release_date = EXCLUDED.release_date,
                      parallels = EXCLUDED.parallels
        RETURNING *
        """,
        {
            "product_id": product_row["id"],
            "name": set_name,
            "display_name": display_name or set_name,
            "slug": slug or set_name.lower().replace(" ", "-"),
            "tcdb_sid": tcdb_sid,
            "set_card_count": set_card_count,
            "release_date": release_date,
            "parallels": parallels,
        },
    )
    return rows[0]


def _upsert_card_record(
    year: int,
    brand: str,
    product: str,
    set_name: str,
    checklist_id: str,
    *,
    card_name: str,
    tcdb_cid: Optional[str],
    set_tcdb_sid: Optional[str],
    players: List[str],
    tcdb_pids: List[str],
    teams: List[str],
    is_rookie: bool,
    is_relic: bool,
    is_autograph: bool,
    autograph_format: Optional[str],
) -> Dict[str, Any]:
    set_row = _fetch_set(year, brand, product, set_name)
    if not set_row:
        raise ValueError("Set must exist before creating a card")

    rows = pg.execute_returning(
        """
        INSERT INTO card_scraper.cards (
            set_id,
            set_tcdb_sid,
            checklist_id,
            tcdb_cid,
            card_name,
            player,
            tcdb_pid,
            team,
            is_rookie,
            is_relic,
            is_autograph,
            autograph_format
        )
        VALUES (
            %(set_id)s,
            %(set_tcdb_sid)s,
            %(checklist_id)s,
            %(tcdb_cid)s,
            %(card_name)s,
            %(player)s,
            %(tcdb_pid)s,
            %(team)s,
            %(is_rookie)s,
            %(is_relic)s,
            %(is_autograph)s,
            %(autograph_format)s
        )
        ON CONFLICT (set_id, checklist_id)
        DO UPDATE SET
            set_tcdb_sid = EXCLUDED.set_tcdb_sid,
            tcdb_cid = EXCLUDED.tcdb_cid,
            card_name = EXCLUDED.card_name,
            player = EXCLUDED.player,
            tcdb_pid = EXCLUDED.tcdb_pid,
            team = EXCLUDED.team,
            is_rookie = EXCLUDED.is_rookie,
            is_relic = EXCLUDED.is_relic,
            is_autograph = EXCLUDED.is_autograph,
            autograph_format = EXCLUDED.autograph_format
        RETURNING *
        """,
        {
            "set_id": set_row["id"],
            "set_tcdb_sid": set_tcdb_sid or set_row.get("tcdb_sid"),
            "checklist_id": checklist_id,
            "tcdb_cid": tcdb_cid,
            "card_name": card_name,
            "player": players,
            "tcdb_pid": tcdb_pids,
            "team": teams,
            "is_rookie": is_rookie,
            "is_relic": is_relic,
            "is_autograph": is_autograph,
            "autograph_format": autograph_format,
        },
    )

    return rows[0]


def _coerce_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if v is not None and str(v).strip()]
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return []
        try:
            parsed = json.loads(stripped)
            if isinstance(parsed, list):
                return [str(v).strip() for v in parsed if v is not None and str(v).strip()]
        except json.JSONDecodeError:
            pass
        return [segment.strip() for segment in stripped.split(",") if segment.strip()]
    return [str(value).strip()]


def _coerce_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "1", "yes", "y"}:
            return True
        if lowered in {"false", "0", "no", "n", ""}:
            return False
    return default


def _coerce_int(value: Any) -> Optional[int]:
    if value is None or value == "":
        return None
    if isinstance(value, int):
        return value
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _coerce_json(value: Any) -> Optional[Any]:
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return None
        try:
            return json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError("Invalid JSON value") from exc
    return value


# --- Item builders ---
def _build_product_item(row: Dict[str, Any]) -> Dict[str, Any]:
    item = {
        "product_id": row.get("id"),
        "tcdb_sid": row.get("tcdb_sid"),
        "EntityType": "PRODUCT",
        "year": row.get("year"),
        "brand": row.get("brand") or "",
        "product": row.get("product") or "",
        "display_name": row.get("display_name"),
        "slug": row.get("slug"),
        "created_at": _serialize_ts(row.get("created_at")),
        "updated_at": _serialize_ts(row.get("updated_at")),
    }
    return item


def _build_set_item(row: Dict[str, Any]) -> Dict[str, Any]:
    name = row.get("name") or ""
    item = {
        "set_id": row.get("id"),
        "tcdb_sid": row.get("tcdb_sid"),
        "EntityType": "SET",
        "year": row.get("year"),
        "brand": row.get("brand") or "",
        "product": row.get("product") or "",
        "name": name,
        "display_name": row.get("display_name") or name,
        "slug": row.get("slug"),
        "set_card_count": row.get("set_card_count"),
        "release_date": row.get("release_date"),
        "parallels": row.get("parallels"),
        "created_at": _serialize_ts(row.get("created_at")),
        "updated_at": _serialize_ts(row.get("updated_at")),
    }
    return item


def _build_card_items(row: Dict[str, Any]) -> List[Dict[str, Any]]:
    players: List[str] = row.get("player") or []
    tcdb_pids: List[str] = row.get("tcdb_pid") or []
    teams: List[str] = row.get("team") or []

    items: List[Dict[str, Any]] = []

    # Extract required fields with safe defaults
    checklist_id = row.get("checklist_id") or ""
    year = row.get("year")
    brand = row.get("brand") or ""
    product = row.get("product") or ""
    set_name = row.get("set_name") or ""

    if not players:
        items.append(
            {
                "card_id": row.get("id"),
                "tcdb_cid": row.get("tcdb_cid"),
                "checklist_id": checklist_id,
                "EntityType": "CARD",
                "year": year,
                "brand": brand,
                "product": product,
                "set": set_name,
                "tcdb_sid": row.get("set_tcdb_sid"),
                "card_name": row.get("card_name"),
                "player": [],
                "tcdb_pid": [],
                "team": teams,
                "is_rookie": row.get("is_rookie", False),
                "is_relic": row.get("is_relic", False),
                "is_autograph": row.get("is_autograph", False),
                "autograph_format": row.get("autograph_format"),
                "created_at": _serialize_ts(row.get("created_at")),
                "updated_at": _serialize_ts(row.get("updated_at")),
            }
        )
        return items

    for idx, player_name in enumerate(players):
        tcdb_pid = tcdb_pids[idx] if idx < len(tcdb_pids) else None
        item = {
            "card_id": row.get("id"),
            "tcdb_cid": row.get("tcdb_cid"),
            "checklist_id": checklist_id,
            "EntityType": "CARD",
            "year": year,
            "brand": brand,
            "product": product,
            "set": set_name,
            "tcdb_sid": row.get("set_tcdb_sid"),
            "composite_key": f"YEAR#{year}#BRAND#{brand}#PRODUCT#{product}#SET#{set_name}#CARD#{checklist_id}",
            "card_name": row.get("card_name"),
            "player": [player_name],
            "tcdb_pid": [tcdb_pid] if tcdb_pid else [],
            "team": teams,
            "is_rookie": row.get("is_rookie", False),
            "is_relic": row.get("is_relic", False),
            "is_autograph": row.get("is_autograph", False),
            "autograph_format": row.get("autograph_format"),
            "created_at": _serialize_ts(row.get("created_at")),
            "updated_at": _serialize_ts(row.get("updated_at")),
        }
        items.append(item)

    return items


# --- Public query functions ---
def query_products_by_year(
    year: int,
    brand: Optional[str] = None,
    limit: Optional[int] = None,
    next_token: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Optional[Dict[str, Any]]]:
    brand = _normalize(brand)
    limit, offset = _parse_pagination(limit, next_token)

    query = """
        SELECT p.id, p.product, p.display_name, p.slug, p.tcdb_sid,
               p.created_at, p.updated_at,
               b.id AS brand_id, b.brand, b.display_name AS brand_display_name,
               y.id AS year_id, y.year, y.display_name AS year_display_name
        FROM card_scraper.products p
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
    """
    params: Dict[str, Any] = {"year": year}

    if brand:
        query += " AND lower(b.brand) = lower(%(brand)s)"
        params["brand"] = brand

    query += " ORDER BY lower(p.display_name), p.id"

    if limit:
        query += " LIMIT %(limit)s OFFSET %(offset)s"
        params.update({"limit": limit, "offset": offset or 0})

    rows = pg.fetch_all(query, params)
    items = [_build_product_item(row) for row in rows]
    next_token_out = _build_next_token(limit, offset, len(rows))
    return items, next_token_out


def get_product(year: int, brand: str, product: str) -> Optional[Dict[str, Any]]:
    row = _fetch_product(year, brand, product)
    if not row:
        return None
    return _build_product_item(row)


def query_sets(
    year: int,
    brand: str,
    product: str,
    limit: Optional[int] = None,
    next_token: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Optional[Dict[str, Any]]]:
    brand = _normalize(brand) or ""
    product = _normalize(product) or ""
    limit, offset = _parse_pagination(limit, next_token)

    query = """
        SELECT s.id, s.name, s.slug, s.tcdb_sid,
               s.set_card_count, s.release_date, s.parallels,
               s.created_at, s.updated_at,
               p.product, b.brand, y.year
        FROM card_scraper.sets s
        JOIN card_scraper.products p ON p.id = s.product_id
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
          AND lower(b.brand) = lower(%(brand)s)
          AND lower(p.product) = lower(%(product)s)
        ORDER BY lower(s.name), s.id
    """
    params: Dict[str, Any] = {"year": year, "brand": brand, "product": product}

    if limit:
        query += " LIMIT %(limit)s OFFSET %(offset)s"
        params.update({"limit": limit, "offset": offset or 0})

    rows = pg.fetch_all(query, params)
    items = [_build_set_item(row) for row in rows]
    next_token_out = _build_next_token(limit, offset, len(rows))
    return items, next_token_out


def get_set(year: int, brand: str, product: str, set_name: str) -> Optional[Dict[str, Any]]:
    row = _fetch_set(year, brand, product, set_name)
    if not row:
        return None
    return _build_set_item(row)


def query_cards_in_set(
    year: int,
    brand: str,
    product: str,
    set_name: str,
    limit: Optional[int] = None,
    next_token: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Optional[Dict[str, Any]]]:
    brand = _normalize(brand) or ""
    product = _normalize(product) or ""
    set_name = _normalize(set_name) or ""
    limit, offset = _parse_pagination(limit, next_token)

    query = """
        SELECT c.id, c.checklist_id, c.tcdb_cid, c.card_name, c.player, c.tcdb_pid, c.team,
               c.is_rookie, c.is_relic, c.is_autograph, c.autograph_format,
               c.created_at, c.updated_at,
               s.name AS set_name, s.tcdb_sid AS set_tcdb_sid,
               p.product, b.brand, y.year
        FROM card_scraper.cards c
        JOIN card_scraper.sets s ON s.id = c.set_id
        JOIN card_scraper.products p ON p.id = s.product_id
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
          AND lower(b.brand) = lower(%(brand)s)
          AND lower(p.product) = lower(%(product)s)
          AND lower(s.name) = lower(%(set_name)s)
        ORDER BY c.checklist_id, c.id
    """
    params: Dict[str, Any] = {
        "year": year,
        "brand": brand,
        "product": product,
        "set_name": set_name,
    }

    if limit:
        query += " LIMIT %(limit)s OFFSET %(offset)s"
        params.update({"limit": limit, "offset": offset or 0})

    rows = pg.fetch_all(query, params)
    items: List[Dict[str, Any]] = []
    for row in rows:
        items.extend(_build_card_items(row))

    next_token_out = _build_next_token(limit, offset, len(rows))
    return items, next_token_out


def query_card_by_checklist(
    year: int,
    brand: str,
    product: str,
    set_name: str,
    checklist_id: str,
) -> List[Dict[str, Any]]:
    row = _fetch_card(year, brand, product, set_name, checklist_id)
    if not row:
        return []
    return _build_card_items(row)


def query_cards_by_player(
    player_name: str,
    limit: Optional[int] = None,
    next_token: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Optional[Dict[str, Any]]]:
    player_name = _normalize(player_name) or ""
    limit, offset = _parse_pagination(limit, next_token)

    query = """
        SELECT c.id, c.checklist_id, c.tcdb_cid, c.card_name, c.player, c.tcdb_pid, c.team,
               c.is_rookie, c.is_relic, c.is_autograph, c.autograph_format,
               c.created_at, c.updated_at,
               s.name AS set_name, s.tcdb_sid AS set_tcdb_sid,
               p.product, b.brand, y.year
        FROM card_scraper.cards c
        JOIN card_scraper.sets s ON s.id = c.set_id
        JOIN card_scraper.products p ON p.id = s.product_id
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE %(player_name)s = ANY(c.player)
        ORDER BY y.year DESC, p.product, s.name, c.checklist_id
    """
    params: Dict[str, Any] = {"player_name": player_name}

    if limit:
        query += " LIMIT %(limit)s OFFSET %(offset)s"
        params.update({"limit": limit, "offset": offset or 0})

    rows = pg.fetch_all(query, params)
    items: List[Dict[str, Any]] = []
    for row in rows:
        items.extend(_build_card_items(row))

    next_token_out = _build_next_token(limit, offset, len(rows))
    return items, next_token_out


# --- Schema validation helpers ---
def _schema_exists(schema_name: str = "card_scraper") -> bool:
    """Check if a PostgreSQL schema exists."""
    try:
        query = """
            SELECT EXISTS(
                SELECT 1
                FROM information_schema.schemata
                WHERE schema_name = %(schema_name)s
            )
        """
        result = pg.fetch_one(query, {"schema_name": schema_name})
        return result.get("exists", False) if result else False
    except Exception as e:
        logger.warning(f"Error checking if schema {schema_name} exists: {e}")
        return False


def _table_exists(schema_name: str, table_name: str) -> bool:
    """Check if a table exists in the specified schema."""
    try:
        query = """
            SELECT EXISTS(
                SELECT 1
                FROM information_schema.tables
                WHERE table_schema = %(schema_name)s
                  AND table_name = %(table_name)s
            )
        """
        result = pg.fetch_one(query, {"schema_name": schema_name, "table_name": table_name})
        return result.get("exists", False) if result else False
    except Exception as e:
        logger.warning(f"Error checking if table {schema_name}.{table_name} exists: {e}")
        return False


def _check_card_scraper_schema() -> bool:
    """Check if card_scraper schema and required tables exist."""
    if not _schema_exists("card_scraper"):
        logger.warning("card_scraper schema does not exist")
        return False
    
    required_tables = ["years", "cards"]
    for table in required_tables:
        if not _table_exists("card_scraper", table):
            logger.warning(f"Required table card_scraper.{table} does not exist")
            return False
    
    return True


def query_distinct_years() -> List[int]:
    """Get all distinct years available in the database."""
    if not _check_card_scraper_schema():
        logger.warning("card_scraper schema or required tables missing, returning empty list")
        return []
    
    query = """
        SELECT year
        FROM card_scraper.years
        ORDER BY year
    """
    try:
        rows = pg.fetch_all(query)
        return [row["year"] for row in rows]
    except Exception as e:
        logger.exception(f"Error executing query_distinct_years: {e}")
        logger.error(f"Query was: {query}")
        raise


def query_distinct_brands(year: int) -> List[str]:
    query = """
        SELECT DISTINCT b.brand
        FROM card_scraper.brands b
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
        ORDER BY b.brand
    """
    rows = pg.fetch_all(query, {"year": year})
    return sorted([row["brand"] for row in rows], key=str.lower)


def query_distinct_products(year: int, brand: str) -> List[str]:
    query = """
        SELECT DISTINCT p.product
        FROM card_scraper.products p
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s AND lower(b.brand) = lower(%(brand)s)
        ORDER BY p.product
    """
    rows = pg.fetch_all(query, {"year": year, "brand": brand})
    return sorted([row["product"] for row in rows], key=str.lower)


def query_distinct_sets(year: int, brand: str, product: str) -> List[str]:
    query = """
        SELECT DISTINCT s.name
        FROM card_scraper.sets s
        JOIN card_scraper.products p ON p.id = s.product_id
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
          AND lower(b.brand) = lower(%(brand)s)
          AND lower(p.product) = lower(%(product)s)
        ORDER BY s.name
    """
    rows = pg.fetch_all(query, {"year": year, "brand": brand, "product": product})
    return sorted([row["name"] for row in rows], key=str.lower)


def query_distinct_checklist_ids(year: int, brand: str, product: str, set_name: str) -> List[str]:
    query = """
        SELECT DISTINCT c.checklist_id
        FROM card_scraper.cards c
        JOIN card_scraper.sets s ON s.id = c.set_id
        JOIN card_scraper.products p ON p.id = s.product_id
        JOIN card_scraper.brands b ON b.id = p.brand_id
        JOIN card_scraper.years y ON y.id = b.year_id
        WHERE y.year = %(year)s
          AND lower(b.brand) = lower(%(brand)s)
          AND lower(p.product) = lower(%(product)s)
          AND lower(s.name) = lower(%(set_name)s)
        ORDER BY c.checklist_id
    """
    rows = pg.fetch_all(
        query,
        {"year": year, "brand": brand, "product": product, "set_name": set_name},
    )
    return [row["checklist_id"] for row in rows]


def query_distinct_players() -> List[str]:
    """Get all distinct player names from the database."""
    if not _check_card_scraper_schema():
        logger.warning("card_scraper schema or required tables missing, returning empty list")
        return []
    
    query = """
        SELECT DISTINCT unnest(player) AS player_name
        FROM card_scraper.cards
        WHERE cardinality(player) > 0
        ORDER BY player_name
    """
    try:
        rows = pg.fetch_all(query)
        return [row["player_name"] for row in rows if row.get("player_name")]
    except Exception as e:
        logger.exception(f"Error executing query_distinct_players: {e}")
        logger.error(f"Query was: {query}")
        # Check if it's a schema/table error vs other SQL error
        error_str = str(e).lower()
        if "does not exist" in error_str or "relation" in error_str:
            logger.warning("Schema or table does not exist, returning empty list")
            return []
        raise


# Editing operations for admin workflows
def get_item_by_keys(pk: str, sk: str) -> Optional[Dict[str, Any]]:
    try:
        parsed = _parse_pk_sk(pk, sk)
    except ValueError as exc:
        logger.warning("get_item_by_keys received invalid keys: %s", exc)
        return None

    if parsed.entity == "PRODUCT":
        row = _fetch_product(parsed.year, parsed.brand or "", parsed.product or "")
        return _build_product_item(row) if row else None

    if parsed.entity == "SET":
        row = _fetch_set(parsed.year, parsed.brand or "", parsed.product or "", parsed.set_name or "")
        return _build_set_item(row) if row else None

    if parsed.entity == "CARD":
        row = _fetch_card(
            parsed.year,
            parsed.brand or "",
            parsed.product or "",
            parsed.set_name or "",
            parsed.checklist_id or "",
        )
        if not row:
            return None
        items = _build_card_items(row)
        if parsed.player:
            # Match by player name in the player array
            for item in items:
                item_players = item.get("player", [])
                if parsed.player in item_players:
                    return item
        return items[0] if items else None

    return None


def put_item(item: Dict[str, Any]) -> Dict[str, Any]:
    pk = item.get("PK")
    sk = item.get("SK")
    if not pk or not sk:
        raise ValueError("PK and SK are required")

    parsed = _parse_pk_sk(pk, sk)
    entity = (item.get("EntityType") or parsed.entity or "").upper()
    if entity != parsed.entity:
        raise ValueError("EntityType does not match PK/SK pattern")

    if entity == "PRODUCT":
        brand_display = item.get("brand_display_name") or item.get("brandDisplayName") or parsed.brand
        product_display = item.get("display_name") or item.get("product_display_name") or parsed.product
        slug = item.get("slug")
        tcdb_sid = item.get("tcdb_sid")

        # Ensure brand record reflects provided display name
        brand_row = _ensure_brand_record(parsed.year, parsed.brand or "", brand_display)
        _ensure_product_record(
            parsed.year,
            parsed.brand or "",
            parsed.product or "",
            display_name=product_display,
            slug=slug,
            tcdb_sid=tcdb_sid,
            brand_row=brand_row,
        )
        row = _fetch_product(parsed.year, parsed.brand or "", parsed.product or "")
        if not row:
            raise RuntimeError("Failed to upsert product record")
        return _build_product_item(row)

    if entity == "SET":
        product_row = _fetch_product(parsed.year, parsed.brand or "", parsed.product or "")
        if not product_row:
            raise ValueError("Product must exist before creating a set")

        display_name = item.get("display_name") or parsed.set_name
        slug = item.get("slug")
        tcdb_sid = item.get("tcdb_sid")
        set_card_count = _coerce_int(item.get("set_card_count") or item.get("setCardCount"))
        release_date = item.get("release_date") or item.get("releaseDate")
        parallels = _coerce_json(item.get("parallels")) if item.get("parallels") is not None else None

        _ensure_set_record(
            parsed.year,
            parsed.brand or "",
            parsed.product or "",
            parsed.set_name or "",
            display_name=display_name,
            slug=slug,
            tcdb_sid=tcdb_sid,
            set_card_count=set_card_count,
            release_date=release_date,
            parallels=parallels,
        )
        row = _fetch_set(parsed.year, parsed.brand or "", parsed.product or "", parsed.set_name or "")
        if not row:
            raise RuntimeError("Failed to upsert set record")
        return _build_set_item(row)

    if entity == "CARD":
        card_name = item.get("card_name") or item.get("cardName")
        if not card_name:
            raise ValueError("card_name is required")
        set_tcdb_sid = item.get("set_tcdb_sid") or item.get("tcdb_sid")
        tcdb_cid = item.get("tcdb_cid")
        players = _coerce_list(item.get("player") or item.get("players"))
        tcdb_pids = _coerce_list(item.get("tcdb_pid") or item.get("tcdbPid"))
        teams = _coerce_list(item.get("team") or item.get("teams"))
        is_rookie = _coerce_bool(item.get("is_rookie"), default=False)
        is_relic = _coerce_bool(item.get("is_relic"), default=False)
        is_autograph = _coerce_bool(item.get("is_autograph"), default=False)
        autograph_format = item.get("autograph_format") or item.get("autographFormat")

        _upsert_card_record(
            parsed.year,
            parsed.brand or "",
            parsed.product or "",
            parsed.set_name or "",
            parsed.checklist_id or "",
            card_name=card_name,
            tcdb_cid=tcdb_cid,
            set_tcdb_sid=set_tcdb_sid,
            players=players,
            tcdb_pids=tcdb_pids,
            teams=teams,
            is_rookie=is_rookie,
            is_relic=is_relic,
            is_autograph=is_autograph,
            autograph_format=autograph_format,
        )
        card_row = _fetch_card(
            parsed.year,
            parsed.brand or "",
            parsed.product or "",
            parsed.set_name or "",
            parsed.checklist_id or "",
        )
        if not card_row:
            raise RuntimeError("Failed to upsert card record")
        items = _build_card_items(card_row)
        if parsed.player:
            # Match by player name in the player array
            for card_item in items:
                item_players = card_item.get("player", [])
                if parsed.player in item_players:
                    return card_item
        return items[0] if items else {}

    raise ValueError(f"Unsupported entity type: {entity}")


def update_item(pk: str, sk: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    existing = get_item_by_keys(pk, sk)
    if not existing:
        raise ValueError("Record not found for update")

    merged = {**existing, **updates}
    merged["PK"] = pk
    merged["SK"] = sk
    merged["EntityType"] = existing.get("EntityType")

    return put_item(merged)


def delete_item(pk: str, sk: str) -> bool:
    try:
        parsed = _parse_pk_sk(pk, sk)
    except ValueError as exc:
        logger.warning("delete_item received invalid keys: %s", exc)
        return False

    if parsed.entity == "PRODUCT":
        row = _fetch_product(parsed.year, parsed.brand or "", parsed.product or "")
        if not row:
            return False
        pg.execute("DELETE FROM card_scraper.products WHERE id = %(id)s", {"id": row["id"]})
        return True

    if parsed.entity == "SET":
        row = _fetch_set(parsed.year, parsed.brand or "", parsed.product or "", parsed.set_name or "")
        if not row:
            return False
        pg.execute("DELETE FROM card_scraper.sets WHERE id = %(id)s", {"id": row["id"]})
        return True

    if parsed.entity == "CARD":
        row = _fetch_card(
            parsed.year,
            parsed.brand or "",
            parsed.product or "",
            parsed.set_name or "",
            parsed.checklist_id or "",
        )
        if not row:
            return False
        pg.execute("DELETE FROM card_scraper.cards WHERE id = %(id)s", {"id": row["id"]})
        return True

    return False

