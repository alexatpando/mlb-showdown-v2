"""
Fetch MLB team logos from Baseball Reference.

This script downloads team logo images from Baseball Reference's CDN
and saves them to the static/team_logos/ directory.
"""
import sys
from pathlib import Path
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: Required packages not installed.")
    print("Please install: pip install requests beautifulsoup4")
    sys.exit(1)

# All 30 MLB team abbreviations
MLB_TEAMS = [
    "BAL", "BOS", "NYY", "TB", "TOR",  # AL East
    "CHW", "CLE", "DET", "KC", "MIN",  # AL Central
    "HOU", "LAA", "OAK", "SEA", "TEX",  # AL West
    "ATL", "MIA", "NYM", "PHI", "WAS",  # NL East
    "CHC", "CIN", "MIL", "PIT", "STL",  # NL Central
    "ARI", "COL", "LAD", "SD", "SF",    # NL West
]

# Some teams use different abbreviations in the CDN
CDN_ABBR_MAP = {
    "TB": "TBR",   # Tampa Bay Rays
    "KC": "KCR",   # Kansas City Royals
    "WAS": "WSN",  # Washington Nationals
    "SD": "SDP",   # San Diego Padres
}

# Baseball Reference URLs
BR_TEAM_URL_TEMPLATE = "https://www.baseball-reference.com/teams/{abbr}/2025.shtml"
BR_CDN_URL_TEMPLATE = "https://cdn.ssref.net/req/202510101/tlogo/br/{abbr}-2025.png"

# Output directory
LOGOS_DIR = Path(__file__).parent.parent / "static" / "team_logos"


def fetch_logo_url_from_page(team_abbr: str) -> str | None:
    """
    Fetch team page and extract logo URL from HTML.
    
    Args:
        team_abbr: Team abbreviation (e.g., "NYY")
    
    Returns:
        Logo URL or None if not found
    """
    url = BR_TEAM_URL_TEMPLATE.format(abbr=team_abbr)
    
    try:
        print(f"  Fetching page: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for logo image - typically in a div with team logo
        logo_img = soup.find('img', {'alt': lambda x: x and 'Logo' in x})
        
        if logo_img and logo_img.get('src'):
            logo_url = logo_img['src']
            # Convert relative URL to absolute if needed
            if logo_url.startswith('//'):
                logo_url = 'https:' + logo_url
            elif logo_url.startswith('/'):
                logo_url = 'https://www.baseball-reference.com' + logo_url
            
            print(f"  Found logo URL: {logo_url}")
            return logo_url
        
        return None
        
    except Exception as e:
        print(f"  ⚠ Error fetching page: {e}")
        return None


def download_logo(team_abbr: str, logo_url: str = None) -> bool:
    """
    Download logo image and save to static directory.
    
    Args:
        team_abbr: Team abbreviation (e.g., "NYY")
        logo_url: Direct logo URL (optional, will try CDN pattern if not provided)
    
    Returns:
        True if successful, False otherwise
    """
    output_path = LOGOS_DIR / f"{team_abbr}.png"
    
    # If logo already exists, skip
    if output_path.exists():
        print(f"  ✓ Logo already exists: {output_path.name}")
        return True
    
    # Try provided URL first, then fall back to direct CDN patterns
    urls_to_try = []
    if logo_url:
        urls_to_try.append(logo_url)
    
    # Try standard abbreviation
    urls_to_try.append(BR_CDN_URL_TEMPLATE.format(abbr=team_abbr))
    
    # Try alternate CDN abbreviation if exists
    if team_abbr in CDN_ABBR_MAP:
        cdn_abbr = CDN_ABBR_MAP[team_abbr]
        urls_to_try.append(BR_CDN_URL_TEMPLATE.format(abbr=cdn_abbr))
        print(f"  Note: Will also try alternate abbreviation '{cdn_abbr}'")
    
    for url in urls_to_try:
        try:
            print(f"  Downloading: {url}")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Verify it's an image
            content_type = response.headers.get('content-type', '')
            if 'image' not in content_type:
                print(f"  ⚠ Not an image: {content_type}")
                continue
            
            # Save the image
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            print(f"  ✓ Saved: {output_path.name} ({len(response.content)} bytes)")
            return True
            
        except Exception as e:
            print(f"  ⚠ Error downloading from {url}: {e}")
            continue
    
    return False


def main():
    """Main function to fetch all team logos."""
    print("=" * 60)
    print("Fetching MLB Team Logos from Baseball Reference")
    print("=" * 60)
    
    # Ensure output directory exists
    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\nOutput directory: {LOGOS_DIR}")
    print(f"Teams to fetch: {len(MLB_TEAMS)}\n")
    
    success_count = 0
    failed_teams = []
    
    for i, team_abbr in enumerate(MLB_TEAMS, 1):
        print(f"\n[{i}/{len(MLB_TEAMS)}] Processing {team_abbr}...")
        
        # Try to fetch logo URL from page first
        logo_url = fetch_logo_url_from_page(team_abbr)
        
        # Download the logo
        if download_logo(team_abbr, logo_url):
            success_count += 1
        else:
            failed_teams.append(team_abbr)
            print(f"  ✗ Failed to download logo for {team_abbr}")
        
        # Be nice to the server - small delay between requests
        if i < len(MLB_TEAMS):
            time.sleep(0.5)
    
    # Print summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"✓ Successfully downloaded: {success_count}/{len(MLB_TEAMS)} logos")
    
    if failed_teams:
        print(f"✗ Failed teams: {', '.join(failed_teams)}")
        print("\nNote: You may need to manually download logos for failed teams.")
    else:
        print("🎉 All logos downloaded successfully!")
    
    print(f"\nLogos saved to: {LOGOS_DIR}")


if __name__ == "__main__":
    main()

