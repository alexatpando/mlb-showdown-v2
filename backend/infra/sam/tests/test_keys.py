import sys
from pathlib import Path

# Add the functions directory to the path
functions_path = Path(__file__).parent.parent.parent / "serverless" / "functions"
sys.path.insert(0, str(functions_path))

from common import repositories as db


def test_key_builders():
    assert db.pk_year(2022) == "YEAR#2022"
    assert db.sk_product("Topps", "Chrome") == "PRODUCT#Topps#Chrome"
    assert db.sk_set("Topps", "Chrome", "Base") == "PRODUCT#Topps#Chrome#SET#Base"
    assert db.sk_card_prefix("Topps", "Chrome", "Base").startswith("PRODUCT#Topps#Chrome#SET#Base#CARD#")
    assert db.sk_card_checklist_prefix("Topps", "Chrome", "Base", "1").endswith("#CARD#1#")
    assert db.gsi1pk_brand("Topps") == "BRAND#Topps"
    assert db.gsi2pk_player("Joey Votto") == "PLAYER#Joey Votto"


