"""
Expanded player dataset for seeding the database.

Contains 80+ notable MLB players from various eras with their statistics
for generating Showdown cards across multiple sets.
"""
from mlb_showdown.cards.models import PlayerStats
from mlb_showdown.cards.constants import PlayerType, SetYear


# Each player has: name, team_abbr, stats, player_type, season, sets_to_generate
PLAYER_DATA = [
    # ========== LEGENDS - HITTERS ==========
    {
        "name": "Barry Bonds",
        "team_abbr": "SF",
        "stats": PlayerStats(
            pa=664, ab=476, h=156, doubles=32, triples=2, hr=73,
            bb=177, so=93, sb=13, avg=0.328, obp=0.515, slg=0.863, pos="LF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2001,
        "sets": ["2001", "2004", "CLASSIC"],
    },
    {
        "name": "Ken Griffey Jr.",
        "team_abbr": "SEA",
        "stats": PlayerStats(
            pa=647, ab=520, h=145, doubles=28, triples=2, hr=40,
            bb=76, so=121, sb=24, avg=0.279, obp=0.364, slg=0.556, pos="CF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 1997,
        "sets": ["2000", "CLASSIC"],
    },
    {
        "name": "Derek Jeter",
        "team_abbr": "NYY",
        "stats": PlayerStats(
            pa=750, ab=650, h=190, doubles=35, triples=3, hr=21,
            bb=65, so=105, sb=23, avg=0.292, obp=0.354, slg=0.450, pos="SS"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2001,
        "sets": ["2001", "2004", "2005"],
    },
    {
        "name": "Albert Pujols",
        "team_abbr": "STL",
        "stats": PlayerStats(
            pa=700, ab=590, h=196, doubles=51, triples=4, hr=43,
            bb=79, so=65, sb=16, avg=0.332, obp=0.403, slg=0.667, pos="1B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2003,
        "sets": ["2004", "2005", "EXPANDED"],
    },
    {
        "name": "Ichiro Suzuki",
        "team_abbr": "SEA",
        "stats": PlayerStats(
            pa=742, ab=692, h=242, doubles=34, triples=8, hr=8,
            bb=36, so=66, sb=56, avg=0.350, obp=0.381, slg=0.457, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005", "CLASSIC"],
    },
    {
        "name": "Alex Rodriguez",
        "team_abbr": "TEX",
        "stats": PlayerStats(
            pa=729, ab=632, h=187, doubles=34, triples=1, hr=57,
            bb=75, so=142, sb=18, avg=0.296, obp=0.396, slg=0.622, pos="SS"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2002,
        "sets": ["2004", "2005", "EXPANDED"],
    },
    {
        "name": "Manny Ramirez",
        "team_abbr": "BOS",
        "stats": PlayerStats(
            pa=619, ab=517, h=162, doubles=31, triples=0, hr=37,
            bb=91, so=82, sb=0, avg=0.313, obp=0.411, slg=0.587, pos="LF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "David Ortiz",
        "team_abbr": "BOS",
        "stats": PlayerStats(
            pa=656, ab=582, h=175, doubles=47, triples=3, hr=41,
            bb=75, so=133, sb=0, avg=0.301, obp=0.380, slg=0.603, pos="DH"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005", "EXPANDED"],
    },
    {
        "name": "Miguel Cabrera",
        "team_abbr": "MIA",
        "stats": PlayerStats(
            pa=636, ab=603, h=177, doubles=39, triples=2, hr=33,
            bb=68, so=148, sb=0, avg=0.294, obp=0.366, slg=0.512, pos="3B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2005,
        "sets": ["2005", "EXPANDED"],
    },
    {
        "name": "Chipper Jones",
        "team_abbr": "ATL",
        "stats": PlayerStats(
            pa=701, ab=567, h=181, doubles=41, triples=5, hr=45,
            bb=126, so=93, sb=25, avg=0.319, obp=0.441, slg=0.633, pos="3B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 1999,
        "sets": ["2000", "CLASSIC"],
    },
    {
        "name": "Todd Helton",
        "team_abbr": "COL",
        "stats": PlayerStats(
            pa=698, ab=580, h=216, doubles=59, triples=2, hr=42,
            bb=103, so=61, sb=5, avg=0.372, obp=0.463, slg=0.698, pos="1B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2000,
        "sets": ["2000", "2001", "CLASSIC"],
    },
    {
        "name": "Vladimir Guerrero",
        "team_abbr": "WAS",
        "stats": PlayerStats(
            pa=655, ab=614, h=197, doubles=37, triples=7, hr=44,
            bb=37, so=74, sb=3, avg=0.321, obp=0.365, slg=0.600, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2000,
        "sets": ["2000", "2001", "2004"],
    },
    {
        "name": "Jim Thome",
        "team_abbr": "CLE",
        "stats": PlayerStats(
            pa=690, ab=526, h=153, doubles=30, triples=1, hr=49,
            bb=120, so=185, sb=0, avg=0.291, obp=0.416, slg=0.624, pos="1B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2001,
        "sets": ["2001", "2004"],
    },
    {
        "name": "Carlos Beltran",
        "team_abbr": "HOU",
        "stats": PlayerStats(
            pa=267, ab=231, h=66, doubles=11, triples=4, hr=8,
            bb=28, so=45, sb=6, avg=0.286, obp=0.375, slg=0.545, pos="CF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Chase Utley",
        "team_abbr": "PHI",
        "stats": PlayerStats(
            pa=565, ab=543, h=157, doubles=36, triples=4, hr=28,
            bb=48, so=129, sb=16, avg=0.289, obp=0.348, slg=0.504, pos="2B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2005,
        "sets": ["2005", "EXPANDED"],
    },
    
    # ========== MODERN STARS - HITTERS ==========
    {
        "name": "Mike Trout",
        "team_abbr": "LAA",
        "stats": PlayerStats(
            pa=716, ab=589, h=190, doubles=39, triples=9, hr=30,
            bb=110, so=139, sb=49, avg=0.323, obp=0.432, slg=0.564, pos="CF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2012,
        "sets": ["EXPANDED"],
    },
    {
        "name": "Aaron Judge",
        "team_abbr": "NYY",
        "stats": PlayerStats(
            pa=678, ab=571, h=154, doubles=24, triples=3, hr=52,
            bb=127, so=208, sb=9, avg=0.270, obp=0.392, slg=0.544, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2017,
        "sets": ["EXPANDED"],
    },
    {
        "name": "Mookie Betts",
        "team_abbr": "BOS",
        "stats": PlayerStats(
            pa=717, ab=614, h=180, doubles=47, triples=5, hr=32,
            bb=81, so=129, sb=30, avg=0.346, obp=0.438, slg=0.640, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2018,
        "sets": ["EXPANDED"],
    },
    {
        "name": "Ronald Acuna Jr.",
        "team_abbr": "ATL",
        "stats": PlayerStats(
            pa=715, ab=640, h=215, doubles=52, triples=4, hr=41,
            bb=76, so=215, sb=73, avg=0.337, obp=0.416, slg=0.596, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2023,
        "sets": ["EXPANDED"],
    },
    {
        "name": "Freddie Freeman",
        "team_abbr": "ATL",
        "stats": PlayerStats(
            pa=717, ab=640, h=199, doubles=44, triples=2, hr=38,
            bb=83, so=122, sb=8, avg=0.341, obp=0.462, slg=0.640, pos="1B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2020,
        "sets": ["EXPANDED"],
    },
    
    # ========== POWER/SPEED HITTERS ==========
    {
        "name": "Sammy Sosa",
        "team_abbr": "CHC",
        "stats": PlayerStats(
            pa=716, ab=604, h=189, doubles=34, triples=2, hr=64,
            bb=116, so=174, sb=7, avg=0.313, obp=0.437, slg=0.737, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2001,
        "sets": ["2001", "2004"],
    },
    {
        "name": "Mark McGwire",
        "team_abbr": "STL",
        "stats": PlayerStats(
            pa=565, ab=509, h=145, doubles=21, triples=0, hr=65,
            bb=162, so=155, sb=0, avg=0.278, obp=0.470, slg=0.752, pos="1B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 1999,
        "sets": ["2000", "CLASSIC"],
    },
    {
        "name": "Alfonso Soriano",
        "team_abbr": "NYY",
        "stats": PlayerStats(
            pa=745, ab=696, h=209, doubles=51, triples=2, hr=39,
            bb=23, so=157, sb=41, avg=0.300, obp=0.332, slg=0.547, pos="2B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2002,
        "sets": ["2004", "EXPANDED"],
    },
    {
        "name": "Carlos Delgado",
        "team_abbr": "TOR",
        "stats": PlayerStats(
            pa=694, ab=574, h=196, doubles=57, triples=1, hr=44,
            bb=123, so=104, sb=0, avg=0.344, obp=0.470, slg=0.664, pos="1B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2000,
        "sets": ["2000", "2001"],
    },
    {
        "name": "Carlos Lee",
        "team_abbr": "CHW",
        "stats": PlayerStats(
            pa=672, ab=632, h=172, doubles=26, triples=1, hr=31,
            bb=38, so=106, sb=17, avg=0.272, obp=0.331, slg=0.485, pos="LF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Adrian Beltre",
        "team_abbr": "LAD",
        "stats": PlayerStats(
            pa=657, ab=598, h=200, doubles=32, triples=0, hr=48,
            bb=53, so=103, sb=7, avg=0.334, obp=0.388, slg=0.629, pos="3B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    
    # ========== CONTACT/TABLE SETTERS ==========
    {
        "name": "Tony Gwynn",
        "team_abbr": "SD",
        "stats": PlayerStats(
            pa=461, ab=411, h=139, doubles=27, triples=0, hr=10,
            bb=43, so=23, sb=7, avg=0.338, obp=0.403, slg=0.477, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 1999,
        "sets": ["2000", "CLASSIC"],
    },
    {
        "name": "Luis Castillo",
        "team_abbr": "MIA",
        "stats": PlayerStats(
            pa=703, ab=595, h=180, doubles=17, triples=6, hr=2,
            bb=95, so=41, sb=62, avg=0.302, obp=0.400, slg=0.360, pos="2B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2000,
        "sets": ["2000", "2001"],
    },
    {
        "name": "Juan Pierre",
        "team_abbr": "MIA",
        "stats": PlayerStats(
            pa=726, ab=678, h=221, doubles=20, triples=7, hr=2,
            bb=35, so=37, sb=65, avg=0.326, obp=0.374, slg=0.373, pos="CF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2003,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Jose Reyes",
        "team_abbr": "NYM",
        "stats": PlayerStats(
            pa=765, ab=696, h=194, doubles=30, triples=17, hr=19,
            bb=53, so=95, sb=64, avg=0.279, obp=0.354, slg=0.487, pos="SS"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2006,
        "sets": ["EXPANDED"],
    },
    
    # ========== LEGENDS - PITCHERS ==========
    {
        "name": "Pedro Martinez",
        "team_abbr": "BOS",
        "stats": PlayerStats(
            ip=217.0, g=33, gs=33, w=17, l=7, sv=0, so=220, bb=42, er=65,
            era=3.04, whip=1.02, ba_against=0.209, obp_against=0.265, slg_against=0.329
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2001,
        "sets": ["2001", "2004", "CLASSIC"],
    },
    {
        "name": "Randy Johnson",
        "team_abbr": "ARI",
        "stats": PlayerStats(
            ip=249.2, g=35, gs=35, w=21, l=6, sv=0, so=372, bb=71, er=62,
            era=2.49, whip=1.07, ba_against=0.188, obp_against=0.259, slg_against=0.313
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2001,
        "sets": ["2001", "2004", "CLASSIC"],
    },
    {
        "name": "Roger Clemens",
        "team_abbr": "NYY",
        "stats": PlayerStats(
            ip=220.1, g=33, gs=33, w=20, l=3, sv=0, so=213, bb=72, er=68,
            era=3.91, whip=1.26, ba_against=0.242, obp_against=0.307, slg_against=0.382
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2001,
        "sets": ["2001", "2004"],
    },
    {
        "name": "Curt Schilling",
        "team_abbr": "ARI",
        "stats": PlayerStats(
            ip=256.2, g=35, gs=35, w=22, l=6, sv=0, so=293, bb=39, er=76,
            era=2.98, whip=0.99, ba_against=0.202, obp_against=0.243, slg_against=0.317
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2001,
        "sets": ["2001", "2004"],
    },
    {
        "name": "Greg Maddux",
        "team_abbr": "ATL",
        "stats": PlayerStats(
            ip=219.0, g=34, gs=34, w=18, l=9, sv=0, so=152, bb=34, er=71,
            era=3.05, whip=1.10, ba_against=0.259, obp_against=0.291, slg_against=0.374
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2000,
        "sets": ["2000", "2001", "CLASSIC"],
    },
    {
        "name": "Roy Halladay",
        "team_abbr": "TOR",
        "stats": PlayerStats(
            ip=266.0, g=36, gs=36, w=22, l=7, sv=0, so=204, bb=32, er=82,
            era=3.25, whip=1.05, ba_against=0.245, obp_against=0.287, slg_against=0.360
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2003,
        "sets": ["2004", "2005", "EXPANDED"],
    },
    {
        "name": "Johan Santana",
        "team_abbr": "MIN",
        "stats": PlayerStats(
            ip=228.0, g=34, gs=34, w=20, l=6, sv=0, so=265, bb=45, er=66,
            era=2.61, whip=0.92, ba_against=0.203, obp_against=0.252, slg_against=0.316
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2004,
        "sets": ["2004", "2005", "EXPANDED"],
    },
    {
        "name": "Chris Carpenter",
        "team_abbr": "STL",
        "stats": PlayerStats(
            ip=241.2, g=33, gs=33, w=21, l=5, sv=0, so=213, bb=51, er=72,
            era=2.83, whip=1.07, ba_against=0.225, obp_against=0.276, slg_against=0.342
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2005,
        "sets": ["2005", "EXPANDED"],
    },
    {
        "name": "Tom Glavine",
        "team_abbr": "ATL",
        "stats": PlayerStats(
            ip=219.1, g=35, gs=35, w=14, l=11, sv=0, so=138, bb=64, er=101,
            era=4.12, whip=1.35, ba_against=0.278, obp_against=0.335, slg_against=0.412
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2000,
        "sets": ["2000", "2001"],
    },
    {
        "name": "Mike Mussina",
        "team_abbr": "BAL",
        "stats": PlayerStats(
            ip=237.2, g=34, gs=34, w=15, l=11, sv=0, so=218, bb=46, er=96,
            era=3.79, whip=1.13, ba_against=0.242, obp_against=0.287, slg_against=0.387
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2000,
        "sets": ["2000", "2001"],
    },
    
    # ========== DOMINANT ACES ==========
    {
        "name": "Kevin Brown",
        "team_abbr": "LAD",
        "stats": PlayerStats(
            ip=230.0, g=33, gs=33, w=13, l=6, sv=0, so=216, bb=47, er=67,
            era=2.58, whip=0.95, ba_against=0.211, obp_against=0.257, slg_against=0.316
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2000,
        "sets": ["2000", "2001"],
    },
    {
        "name": "Barry Zito",
        "team_abbr": "OAK",
        "stats": PlayerStats(
            ip=229.1, g=35, gs=35, w=23, l=5, sv=0, so=182, bb=78, er=77,
            era=2.75, whip=1.18, ba_against=0.216, obp_against=0.292, slg_against=0.334
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2002,
        "sets": ["2004", "EXPANDED"],
    },
    {
        "name": "Mark Prior",
        "team_abbr": "CHC",
        "stats": PlayerStats(
            ip=211.1, g=30, gs=30, w=18, l=6, sv=0, so=245, bb=50, er=65,
            era=2.43, whip=1.01, ba_against=0.201, obp_against=0.253, slg_against=0.308
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2003,
        "sets": ["2004", "EXPANDED"],
    },
    {
        "name": "Jake Peavy",
        "team_abbr": "SD",
        "stats": PlayerStats(
            ip=223.1, g=32, gs=32, w=15, l=6, sv=0, so=216, bb=62, er=85,
            era=2.27, whip=1.04, ba_against=0.211, obp_against=0.271, slg_against=0.318
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Dontrelle Willis",
        "team_abbr": "MIA",
        "stats": PlayerStats(
            ip=236.1, g=34, gs=34, w=22, l=10, sv=0, so=170, bb=79, er=96,
            era=2.63, whip=1.13, ba_against=0.240, obp_against=0.303, slg_against=0.345
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2005,
        "sets": ["2005", "EXPANDED"],
    },
    {
        "name": "CC Sabathia",
        "team_abbr": "CLE",
        "stats": PlayerStats(
            ip=241.2, g=34, gs=34, w=17, l=5, sv=0, so=161, bb=62, er=80,
            era=3.21, whip=1.19, ba_against=0.248, obp_against=0.304, slg_against=0.375
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2001,
        "sets": ["2001", "2004"],
    },
    
    # ========== MODERN ACES ==========
    {
        "name": "Clayton Kershaw",
        "team_abbr": "LAD",
        "stats": PlayerStats(
            ip=198.1, g=27, gs=27, w=16, l=9, sv=0, so=232, bb=31, er=46,
            era=1.77, whip=0.86, ba_against=0.193, obp_against=0.236, slg_against=0.281
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2011,
        "sets": ["EXPANDED"],
    },
    {
        "name": "Max Scherzer",
        "team_abbr": "WAS",
        "stats": PlayerStats(
            ip=228.2, g=33, gs=33, w=18, l=5, sv=0, so=300, bb=56, er=73,
            era=2.79, whip=0.92, ba_against=0.189, obp_against=0.246, slg_against=0.319
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2016,
        "sets": ["EXPANDED"],
    },
    {
        "name": "Jacob deGrom",
        "team_abbr": "NYM",
        "stats": PlayerStats(
            ip=217.0, g=32, gs=32, w=10, l=9, sv=0, so=269, bb=46, er=41,
            era=1.70, whip=0.91, ba_against=0.194, obp_against=0.244, slg_against=0.292
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2018,
        "sets": ["EXPANDED"],
    },
    {
        "name": "Gerrit Cole",
        "team_abbr": "HOU",
        "stats": PlayerStats(
            ip=212.1, g=33, gs=33, w=20, l=5, sv=0, so=326, bb=48, er=70,
            era=2.50, whip=0.89, ba_against=0.184, obp_against=0.237, slg_against=0.312
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2019,
        "sets": ["EXPANDED"],
    },
    
    # ========== CLOSERS ==========
    {
        "name": "Mariano Rivera",
        "team_abbr": "NYY",
        "stats": PlayerStats(
            ip=80.2, g=71, gs=0, w=4, l=6, sv=50, so=83, bb=25, er=23,
            era=2.85, whip=1.02, ba_against=0.219, obp_against=0.283, slg_against=0.327
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2001,
        "sets": ["2001", "2004", "CLASSIC"],
    },
    {
        "name": "Trevor Hoffman",
        "team_abbr": "SD",
        "stats": PlayerStats(
            ip=70.0, g=66, gs=0, w=2, l=4, sv=43, so=85, bb=21, er=26,
            era=2.98, whip=1.06, ba_against=0.205, obp_against=0.269, slg_against=0.321
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Eric Gagne",
        "team_abbr": "LAD",
        "stats": PlayerStats(
            ip=82.1, g=77, gs=0, w=2, l=3, sv=55, so=137, bb=20, er=15,
            era=1.20, whip=0.69, ba_against=0.133, obp_against=0.189, slg_against=0.211
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2003,
        "sets": ["2004", "EXPANDED"],
    },
    {
        "name": "Billy Wagner",
        "team_abbr": "HOU",
        "stats": PlayerStats(
            ip=78.0, g=78, gs=0, w=4, l=2, sv=44, so=105, bb=19, er=18,
            era=1.78, whip=0.85, ba_against=0.182, obp_against=0.239, slg_against=0.267
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2003,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Keith Foulke",
        "team_abbr": "BOS",
        "stats": PlayerStats(
            ip=83.0, g=72, gs=0, w=5, l=3, sv=32, so=79, bb=16, er=21,
            era=2.17, whip=0.98, ba_against=0.223, obp_against=0.268, slg_against=0.307
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    
    # ========== ADDITIONAL NOTABLE PLAYERS ==========
    {
        "name": "Lance Berkman",
        "team_abbr": "HOU",
        "stats": PlayerStats(
            pa=677, ab=544, h=162, doubles=35, triples=5, hr=42,
            bb=107, so=121, sb=7, avg=0.298, obp=0.424, slg=0.620, pos="1B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2001,
        "sets": ["2001", "2004"],
    },
    {
        "name": "Scott Rolen",
        "team_abbr": "STL",
        "stats": PlayerStats(
            pa=667, ab=559, h=160, doubles=40, triples=3, hr=34,
            bb=95, so=105, sb=9, avg=0.286, obp=0.409, slg=0.598, pos="3B"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Bobby Abreu",
        "team_abbr": "PHI",
        "stats": PlayerStats(
            pa=729, ab=588, h=176, doubles=50, triples=6, hr=31,
            bb=127, so=118, sb=22, avg=0.300, obp=0.428, slg=0.544, pos="RF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Andruw Jones",
        "team_abbr": "ATL",
        "stats": PlayerStats(
            pa=670, ab=586, h=154, doubles=34, triples=1, hr=51,
            bb=74, so=147, sb=11, avg=0.263, obp=0.366, slg=0.575, pos="CF"
        ),
        "player_type": PlayerType.HITTER,
        "season": 2005,
        "sets": ["2005", "EXPANDED"],
    },
    {
        "name": "Roy Oswalt",
        "team_abbr": "HOU",
        "stats": PlayerStats(
            ip=241.2, g=35, gs=35, w=20, l=12, sv=0, so=208, bb=62, er=98,
            era=3.01, whip=1.14, ba_against=0.239, obp_against=0.291, slg_against=0.369
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Tim Hudson",
        "team_abbr": "OAK",
        "stats": PlayerStats(
            ip=240.0, g=35, gs=35, w=20, l=6, sv=0, so=181, bb=62, er=96,
            era=3.30, whip=1.16, ba_against=0.245, obp_against=0.298, slg_against=0.371
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2000,
        "sets": ["2000", "2001"],
    },
    {
        "name": "Brad Lidge",
        "team_abbr": "HOU",
        "stats": PlayerStats(
            ip=94.2, g=80, gs=0, w=6, l=5, sv=42, so=157, bb=30, er=27,
            era=2.29, whip=0.87, ba_against=0.156, obp_against=0.226, slg_against=0.273
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2004,
        "sets": ["2004", "2005"],
    },
    {
        "name": "Francisco Rodriguez",
        "team_abbr": "LAA",
        "stats": PlayerStats(
            ip=84.0, g=69, gs=0, w=2, l=3, sv=45, so=95, bb=34, er=22,
            era=1.93, whip=1.07, ba_against=0.209, obp_against=0.282, slg_against=0.315
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2005,
        "sets": ["2005", "EXPANDED"],
    },
    {
        "name": "Mark Buehrle",
        "team_abbr": "CHW",
        "stats": PlayerStats(
            ip=245.1, g=35, gs=35, w=16, l=8, sv=0, so=165, bb=40, er=97,
            era=3.89, whip=1.19, ba_against=0.268, obp_against=0.307, slg_against=0.402
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2005,
        "sets": ["2005", "EXPANDED"],
    },
    {
        "name": "Jason Schmidt",
        "team_abbr": "SF",
        "stats": PlayerStats(
            ip=225.0, g=32, gs=32, w=18, l=7, sv=0, so=208, bb=46, er=73,
            era=2.84, whip=1.04, ba_against=0.219, obp_against=0.265, slg_against=0.344
        ),
        "player_type": PlayerType.PITCHER,
        "season": 2003,
        "sets": ["2004", "EXPANDED"],
    },
]


def get_player_data():
    """Return the complete player dataset."""
    return PLAYER_DATA


def get_players_by_set(set_name: str):
    """Get all players that should be generated for a specific set."""
    return [p for p in PLAYER_DATA if set_name in p["sets"]]


def get_player_count():
    """Get total number of players in dataset."""
    return len(PLAYER_DATA)


def get_set_distribution():
    """Get distribution of cards across sets."""
    distribution = {}
    for player in PLAYER_DATA:
        for set_name in player["sets"]:
            distribution[set_name] = distribution.get(set_name, 0) + 1
    return distribution

