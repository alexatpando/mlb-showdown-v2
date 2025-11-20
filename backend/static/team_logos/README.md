# Team Logos

This directory contains team logo images for all 30 MLB teams, automatically fetched from Baseball Reference.

## Automated Logo Fetching

All team logos are automatically downloaded from Baseball Reference's CDN using the `fetch_team_logos.py` script.

### Fetching Logos

To download or refresh all logos:

```bash
cd backend
uv run scripts/fetch_team_logos.py
```

The script will:
- Download logos from Baseball Reference CDN
- Handle alternate abbreviations (TB→TBR, KC→KCR, WAS→WSN, SD→SDP)
- Skip existing logos (delete to re-download)
- Save to this directory as `{ABBREVIATION}.png`

## CDN URL Pattern

**Standard pattern:**
```
https://cdn.ssref.net/req/202510101/tlogo/br/{ABBREVIATION}-2025.png
```

**Alternate abbreviations:**
- TB (Tampa Bay Rays) → TBR
- KC (Kansas City Royals) → KCR  
- WAS (Washington Nationals) → WSN
- SD (San Diego Padres) → SDP

## All 30 MLB Teams (Complete)

✅ **American League East:**
- BAL.png - Baltimore Orioles
- BOS.png - Boston Red Sox
- NYY.png - New York Yankees
- TB.png - Tampa Bay Rays (fetched as TBR)
- TOR.png - Toronto Blue Jays

✅ **American League Central:**
- CHW.png - Chicago White Sox
- CLE.png - Cleveland Guardians
- DET.png - Detroit Tigers
- KC.png - Kansas City Royals (fetched as KCR)
- MIN.png - Minnesota Twins

✅ **American League West:**
- HOU.png - Houston Astros
- LAA.png - Los Angeles Angels
- OAK.png - Oakland Athletics
- SEA.png - Seattle Mariners
- TEX.png - Texas Rangers

✅ **National League East:**
- ATL.png - Atlanta Braves
- MIA.png - Miami Marlins
- NYM.png - New York Mets
- PHI.png - Philadelphia Phillies
- WAS.png - Washington Nationals (fetched as WSN)

✅ **National League Central:**
- CHC.png - Chicago Cubs
- CIN.png - Cincinnati Reds
- MIL.png - Milwaukee Brewers
- PIT.png - Pittsburgh Pirates
- STL.png - St. Louis Cardinals

✅ **National League West:**
- ARI.png - Arizona Diamondbacks
- COL.png - Colorado Rockies
- LAD.png - Los Angeles Dodgers
- SD.png - San Diego Padres (fetched as SDP)
- SF.png - San Francisco Giants

## Format Details

- **File format:** PNG
- **Naming convention:** `{TEAM_ABBREVIATION}.png`
- **Source:** Baseball Reference CDN
- **Size:** Varies (typically 1-5 KB per logo)

## Usage in Application

Team logos are referenced in the Team model via the `logo_url` field:
```python
logo_url = "/static/team_logos/{ABBREVIATION}.png"
```

The application serves these images from the `/static/team_logos/` endpoint.

