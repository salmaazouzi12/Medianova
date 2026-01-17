# Save this file as run_user_test.py in your project root, then run:
#   python run_user_test.py
import os
import sys
import json
import time

HERE = os.path.abspath(os.path.dirname(__file__))         # path/to/TT_Content_Scraper
REPO_ROOT = os.path.abspath(os.path.join(HERE, ".."))     # path/to/TikTok-Content-Scraper (project root)
# ensure project root is on sys.path so `import TT_Content_Scraper.*` works
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
# also make sure the package src folder is importable
SRC_DIR = os.path.join(HERE, "src")
if os.path.isdir(SRC_DIR) and SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

USERNAME = "yasmine.mabroukk"
PROGRESS_DB = os.path.join("progress_tracking", "scraping_progress.db")
OUTPUT_DIR = "data"
VIDEOS_PER_USER = 5

# Import classes (adjust if your layout differs)
try:
    from src.scraper_functions.base_scraper import BaseScraper
    from src.object_tracker_db import ObjectTracker
    from tt_content_scraper import TT_Content_Scraper
except Exception as e:
    # Try fallback imports
    try:
        from src.scraper_functions.base_scraper import BaseScraper
        from src.object_tracker_db import ObjectTracker
        from TT_Content_Scraper.tt_content_scraper import TT_Content_Scraper
    except Exception as e2:
        print("Import error. Make sure you're running this from the project root.", e2)
        raise

def fetch_and_save_user(username):
    bs = BaseScraper()
    print(f"Fetching user page for {username} ...")
    user_obj = bs.scrape_user(username)
    ids = user_obj.get("itemList", [])
    print("Found itemList count:", len(ids))
    print("First 20 IDs:", ids[:20])
    # Save JSON
    os.makedirs(os.path.join(OUTPUT_DIR, "user_metadata"), exist_ok=True)
    outpath = os.path.join(OUTPUT_DIR, "user_metadata", f"{username}.json")
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(user_obj, f, ensure_ascii=False, indent=2)
    print("Saved user metadata to", outpath)
    return user_obj

def add_user_to_tracker(username, db_path):
    t = ObjectTracker(db_path)
    t.add_objects([username], type="user")
    print("Added", username, "to tracker DB:", db_path)
    t.close()

def run_scraper_process_users(db_path, output_dir, videos_per_user):
    scraper = TT_Content_Scraper(
        wait_time=0.35,
        output_files_fp=output_dir,
        progress_file_fn=db_path,
        clear_console=False,
        videos_per_user=videos_per_user
    )
    # Start processing only user objects: will enqueue up to videos_per_user content IDs
    try:
        scraper.scrape_pending(only_users=True)
    except AssertionError as e:
        print("Scraping finished (expected):", e)
    except KeyboardInterrupt:
        print("Scraping interrupted by user.")
    except Exception as e:
        print("Scraper error:", e)

if __name__ == "__main__":
    # 1) Fetch & save user JSON and print found IDs
    user_obj = fetch_and_save_user(USERNAME)

    # 2) Add the user to tracker DB so the scraper will pick it up
    add_user_to_tracker(USERNAME, PROGRESS_DB)

    # 3) Run the scraper (only users) to enqueue videos into tracker
    print(f"Now running the scraper to process user objects and enqueue up to {VIDEOS_PER_USER} videos.")
    run_scraper_process_users(PROGRESS_DB, OUTPUT_DIR, VIDEOS_PER_USER)

    print("Done. Check:")
    print(" - saved JSON:", os.path.join(OUTPUT_DIR, "user_metadata", f"{USERNAME}.json"))
    print(" - tracker DB:", PROGRESS_DB)
    print(" - content files/metadata may appear under:", os.path.join(OUTPUT_DIR, "content_metadata"))