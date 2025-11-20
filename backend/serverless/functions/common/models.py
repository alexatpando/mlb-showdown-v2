from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# --- Base Entity ---
class BaseEntity(BaseModel):
    PK: str
    SK: str
    EntityType: str
    created_at: datetime = Field(default_factory=datetime.now(datetime.timezone.utc))
    updated_at: datetime = Field(default_factory=datetime.now(datetime.timezone.utc))


# --- YEAR ---
class Year(BaseEntity):
    EntityType: str = Field(default="YEAR", const=True)
    year: int
    display_name: str
    total_releases: Optional[int] = 0


# --- BRAND ---
class Brand(BaseEntity):
    EntityType: str = Field(default="BRAND", const=True)
    brand: str
    display_name: str


# --- PRODUCT ---
class Product(BaseEntity):
    EntityType: str = Field(default="PRODUCT", const=True)
    product: str
    display_name: str
    brand: str
    slug: str
    tcdb_sid: str


# --- CHECKLIST ---
class Checklist(BaseEntity):
    EntityType: str = Field(default="CHECKLIST", const=True)
    name: str
    display_name: str
    link: str
    source: str


# --- SET ---
class SetEntity(BaseEntity):
    EntityType: str = Field(default="SET", const=True)
    name: str
    set_card_count: Optional[int]
    release_date: Optional[str]  # use str for raw date or datetime if you normalize
    parallels: Optional[List[str]] = None


# --- CARD ---
class Card(BaseEntity):
    EntityType: str = Field(default="CARD", const=True)
    checklist_id: str
    tcdb_cid: str
    card_name: str
    player: List[str]
    tcdb_pid: List[str]
    team: List[str]
    is_rookie: bool
    is_relic: bool
    is_autograph: bool
    autograph_format: Optional[str] = None
    GSI2PK: Optional[str] = None
    GSI2SK: Optional[str] = None


# --- Utility Factory Methods ---
def build_year(year: int, total_releases: int = 0) -> Year:
    return Year(
        PK=f"YEAR#{year}",
        SK=f"METADATA#{year}",
        year=year,
        display_name=str(year),
        total_releases=total_releases,
    )


def build_brand(year: int, brand: str, display_name: str) -> Brand:
    return Brand(
        PK=f"YEAR#{year}",
        SK=f"BRAND#{brand.upper()}",
        brand=brand,
        display_name=display_name,
    )


def build_product(year: int, brand: str, product: str, slug: str, tcdb_sid: str, display_name: str) -> Product:
    return Product(
        PK=f"YEAR#{year}#BRAND#{brand.upper()}",
        SK=f"PRODUCT#{product.upper()}",
        product=product,
        brand=brand,
        slug=slug,
        tcdb_sid=tcdb_sid,
        display_name=display_name,
    )


def build_set(year: int, brand: str, product: str, set_name: str, set_card_count: int, release_date: str, parallels: List[str]) -> SetEntity:
    return SetEntity(
        PK=f"YEAR#{year}#BRAND#{brand.upper()}#PRODUCT#{product.upper()}",
        SK=f"SET#{set_name.upper()}",
        name=set_name,
        set_card_count=set_card_count,
        release_date=release_date,
        parallels=parallels,
    )


def build_card(
    year: int,
    tcdb_sid: str,
    set_name: str,
    checklist_id: str,
    tcdb_cid: str,
    card_name: str,
    player: List[str],
    tcdb_pid: List[str],
    team: List[str],
    is_rookie: bool,
    is_relic: bool,
    is_autograph: bool,
    autograph_format: Optional[str] = None,
) -> Card:
    return Card(
        PK=f"YEAR#{year}#PRODUCT#{tcdb_sid}#SET#{set_name.upper()}",
        SK=f"CARD#{checklist_id}",
        checklist_id=checklist_id,
        tcdb_cid=tcdb_cid,
        card_name=card_name,
        player=player,
        tcdb_pid=tcdb_pid,
        team=team,
        is_rookie=is_rookie,
        is_relic=is_relic,
        is_autograph=is_autograph,
        autograph_format=autograph_format,
        GSI2PK=f"PLAYER#{tcdb_pid[0]}" if tcdb_pid else None,
        GSI2SK=f"YEAR#{year}#PRODUCT#{tcdb_sid}#SET#{set_name.upper()}#CARD#{checklist_id}"
    )
