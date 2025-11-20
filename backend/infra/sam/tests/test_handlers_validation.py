import sys
from pathlib import Path

# Add the functions directory to the path
functions_path = Path(__file__).parent.parent.parent / "serverless" / "functions"
sys.path.insert(0, str(functions_path))

from handlers import products, sets, cards, players


def _wrap_query(params=None, path_params=None):
    return {
        "queryStringParameters": params or {},
        "pathParameters": path_params or {},
        "rawPath": "/"
    }


def test_products_missing_year():
    res = products.get_products(_wrap_query({}))
    assert res["statusCode"] == 400


def test_set_missing_params():
    res = sets.get_set(_wrap_query({}))
    assert res["statusCode"] == 400


def test_cards_missing_params():
    res = cards.list_cards(_wrap_query({}))
    assert res["statusCode"] == 400


def test_players_missing_param():
    res = players.list_player_cards(_wrap_query({}, {}))
    assert res["statusCode"] == 400


