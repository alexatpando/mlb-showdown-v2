# Complete MLB Teams - Planning

## Overview

Expand the MLB Showdown database to include all 30 current MLB teams, eliminating team abbreviation warnings during seeding and enabling complete player coverage.

## Problem Statement

Currently, only 10 MLB teams were seeded in the database, but the player data contains players from 30+ teams. This caused:
- Team abbreviation warnings during seeding
- Many players unable to be added to the database
- Incomplete team coverage for card browsing

## Solution Approach

### Phase 1: Add All 30 MLB Teams
Add complete team data with official branding to the seed_teams() function in `backend/scripts/seed_database.py`.

**Data required for each team:**
- name: Full team name
- abbreviation: Standard 3-letter MLB abbreviation
- city: Team city
- primary_color: Official team primary color (hex)
- secondary_color: Official team secondary color (hex)
- league: AL or NL
- division: East, Central, or West

**Teams organized by division:**

American League East:
- BAL (Baltimore Orioles)
- BOS (Boston Red Sox) ✓ existing
- NYY (New York Yankees) ✓ existing
- TB (Tampa Bay Rays)
- TOR (Toronto Blue Jays)

American League Central:
- CHW (Chicago White Sox)
- CLE (Cleveland Guardians)
- DET (Detroit Tigers)
- KC (Kansas City Royals)
- MIN (Minnesota Twins)

American League West:
- HOU (Houston Astros)
- LAA (Los Angeles Angels)
- OAK (Oakland Athletics)
- SEA (Seattle Mariners) ✓ existing
- TEX (Texas Rangers) ✓ existing

National League East:
- ATL (Atlanta Braves) ✓ existing
- MIA (Miami Marlins)
- NYM (New York Mets)
- PHI (Philadelphia Phillies)
- WAS (Washington Nationals)

National League Central:
- CHC (Chicago Cubs) ✓ existing
- CIN (Cincinnati Reds)
- MIL (Milwaukee Brewers)
- PIT (Pittsburgh Pirates)
- STL (St. Louis Cardinals) ✓ existing

National League West:
- ARI (Arizona Diamondbacks) ✓ existing
- COL (Colorado Rockies)
- LAD (Los Angeles Dodgers) ✓ existing
- SD (San Diego Padres)
- SF (San Francisco Giants) ✓ existing

### Phase 2: Add Team Logos
Obtain PNG logo images for all 30 teams and add them to `backend/static/team_logos/`.

**Existing logos:** 9/30
- ARI, ATL, BOS, CHC, NYY, SEA, SF, STL, TEX

**Required logos:** 21/30
- See `backend/static/team_logos/README.md` for complete list

### Phase 3: Fix Team Abbreviation Mismatches
Update player_data.py to use current team abbreviations that match the database.

**Required changes:**
- "FLA" → "MIA" (Florida Marlins became Miami Marlins)
- "LA" → "LAD" (Standardize Los Angeles Dodgers abbreviation)
- "MON" → "WAS" (Montreal Expos became Washington Nationals)

**Players affected:**
- Miguel Cabrera (FLA → MIA)
- Luis Castillo (FLA → MIA)
- Juan Pierre (FLA → MIA)
- Dontrelle Willis (FLA → MIA)
- Vladimir Guerrero (MON → WAS)
- Adrian Beltre (LA → LAD)
- Kevin Brown (LA → LAD)
- Clayton Kershaw (LA → LAD)
- Eric Gagne (LA → LAD)

## Expected Outcomes

After implementation:
- ✅ All 30 MLB teams in database
- ✅ All 80+ players seed without warnings
- ✅ Complete MLB team coverage
- ✅ Official team branding with accurate colors
- 🔄 Team logos (pending manual addition)

## Technical Considerations

- Maintain backward compatibility with existing teams
- Use official MLB team colors (researched from team style guides)
- Follow existing database schema (no migrations needed)
- Idempotent seeding (safe to run multiple times)

## Implementation Strategy

1. Research official team colors from MLB team style guides
2. Update seed_teams() function with complete team list
3. Fix team abbreviations in player_data.py
4. Test seeding to verify no warnings
5. Document logo requirements for manual addition
6. Verify all players seed successfully

## Testing Plan

1. Run seed script on fresh database
2. Verify all 30 teams created
3. Verify no team abbreviation warnings
4. Confirm all players from player_data.py are added
5. Check database team count = 30
6. Verify team branding data is correct

