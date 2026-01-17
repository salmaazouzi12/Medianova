import json
import requests
from pathlib import Path
from datetime import datetime
import time
import sys

def find_data_directory():
    """Find the data directory by checking multiple possible locations."""
    script_path = Path(__file__).resolve()
    
    # Possible locations for data directory (in order of priority)
    possible_paths = [
        # If running from /app, data is at /app/data/
        Path.cwd() / "data",
        # If script is in backend/app/scripts/, data might be at project root
        script_path.parent.parent.parent.parent / "data",
        # If script is in backend/app/scripts/, data is in backend/data/
        script_path.parent.parent.parent / "data",
        # If script is in backend/app/scripts/, data is in backend/app/data/
        script_path.parent.parent / "data",
        # Other possible locations
        Path.cwd() / "backend" / "data",
        Path.cwd() / "backend" / "app" / "data",
    ]
    
    for path in possible_paths:
        user_metadata = path / "user_metadata"
        if user_metadata.exists():
            print(f"[INFO] Found data directory at: {path}")
            return path
    
    return None

# === FIND PATHS DYNAMICALLY ===
SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = find_data_directory()

if DATA_DIR:
    USER_METADATA_DIR = DATA_DIR / "user_metadata"
    AVATAR_DIR = DATA_DIR / "avatars"
    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
else:
    USER_METADATA_DIR = None
    AVATAR_DIR = None

def check_url_expiration(url):
    """Check if a TikTok URL has expired based on x-expires parameter."""
    try:
        if 'x-expires=' in url:
            expires_str = url.split('x-expires=')[1].split('&')[0]
            expires_timestamp = int(expires_str)
            current_timestamp = int(time.time())
            
            if current_timestamp > expires_timestamp:
                expires_date = datetime.fromtimestamp(expires_timestamp)
                return True, expires_date
            return False, None
        return False, None
    except:
        return False, None

def download_avatar(json_path, force_redownload=False):
    """Download avatar image for a single user from their metadata JSON."""
    try:
        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)

        # Navigate the JSON structure
        user = data.get("user", {}).get("user", {})
        username = user.get("uniqueId", "unknown_user")
        avatar_url = user.get("avatarLarger")

        if not avatar_url:
            print(f"[WARN] No avatar URL found for {username}")
            return False

        output_file = AVATAR_DIR / f"{username}.jpg"

        # Check if URL has expired
        is_expired, expire_date = check_url_expiration(avatar_url)
        if is_expired:
            print(f"[ERROR] Avatar URL expired for {username} (expired on {expire_date})")
            print(f"        You need to re-scrape user metadata for {username}")
            return False

        # Skip if already downloaded (unless force_redownload)
        if output_file.exists() and not force_redownload:
            print(f"[SKIP] Avatar already exists for {username}")
            return True

        # Download the avatar with proper headers
        print(f"[DOWNLOADING] {username}...")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.tiktok.com/'
        }
        
        response = requests.get(avatar_url, headers=headers, timeout=15)
        response.raise_for_status()

        # Verify we got an image
        content_type = response.headers.get('content-type', '')
        if 'image' not in content_type:
            print(f"[ERROR] URL did not return an image for {username}")
            return False

        # Save the image
        output_file.write_bytes(response.content)
        print(f"[SUCCESS] Downloaded avatar for {username} ({len(response.content)} bytes)")
        return True

    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON in {json_path.name}: {e}")
        return False
    except requests.HTTPError as e:
        if e.response.status_code == 403:
            print(f"[ERROR] Access forbidden for {username} - URL likely expired")
        else:
            print(f"[ERROR] HTTP {e.response.status_code} for {username}")
        return False
    except requests.RequestException as e:
        print(f"[ERROR] Download failed for {json_path.name}: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Unexpected error for {json_path.name}: {e}")
        return False

def main(force_redownload=False):
    """Main function to download all avatars."""
    print(f"\n{'='*60}")
    print(f"Avatar Downloader for TikTok Influencers")
    print(f"{'='*60}")
    print(f"Current working directory: {Path.cwd()}")
    print(f"Script location: {SCRIPT_DIR}")
    
    # Check if we found the data directory
    if not DATA_DIR:
        print(f"\n[ERROR] Could not find data directory!")
        print(f"[ERROR] Searched in:")
        script_path = Path(__file__).resolve()
        for path in [
            script_path.parent.parent.parent / "data",
            script_path.parent.parent / "data",
            Path.cwd() / "backend" / "data",
            Path.cwd() / "backend" / "app" / "data",
        ]:
            print(f"        - {path} {'(exists)' if path.exists() else '(not found)'}")
        print(f"\n[HELP] Please check your directory structure.")
        print(f"[HELP] Expected structure:")
        print(f"       backend/")
        print(f"       ├── data/")
        print(f"       │   ├── user_metadata/")
        print(f"       │   └── avatars/")
        print(f"       └── app/")
        print(f"           └── scripts/")
        print(f"               └── download_all_avatars.py")
        sys.exit(1)
    
    print(f"Data directory: {DATA_DIR}")
    print(f"User metadata: {USER_METADATA_DIR}")
    print(f"Avatar output: {AVATAR_DIR}")
    print(f"Force redownload: {force_redownload}")
    print(f"{'='*60}\n")

    # Get all JSON files
    files = list(USER_METADATA_DIR.glob("*.json"))
    print(f"Found {len(files)} user metadata files\n")

    if not files:
        print("[WARN] No JSON files found in user_metadata directory")
        print(f"[WARN] Checked: {USER_METADATA_DIR}")
        return

    # Download avatars
    success_count = 0
    
    for i, file in enumerate(files, 1):
        print(f"\n[{i}/{len(files)}] Processing {file.name}...")
        result = download_avatar(file, force_redownload)
        if result:
            success_count += 1
        
        # Small delay to avoid rate limiting
        if i < len(files):
            time.sleep(0.5)

    # Summary
    print(f"\n{'='*60}")
    print(f"Download Complete!")
    print(f"Successfully downloaded: {success_count}/{len(files)}")
    print(f"Avatars saved to: {AVATAR_DIR}")
    
    # List downloaded files
    downloaded_avatars = list(AVATAR_DIR.glob("*.jpg"))
    print(f"Total avatars in folder: {len(downloaded_avatars)}")
    
    if success_count < len(files):
        print(f"\n[NOTE] Some avatars failed to download.")
        print(f"       This is likely due to expired URLs in the metadata.")
        print(f"       Re-run your user metadata scraper to get fresh URLs.")
    
    print(f"{'='*60}\n")

if __name__ == "__main__":
    # Set to True to re-download existing avatars
    main(force_redownload=False)