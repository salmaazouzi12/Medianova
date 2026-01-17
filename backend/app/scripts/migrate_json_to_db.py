import json
import sys
from pathlib import Path
from datetime import datetime

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.db import SessionLocal
from backend.app.models import (
    Influencer, InfluencerStats,
    Video, FileMetadata, Music,
    Brand, VideoBrand,
    Hashtag, VideoHashtag
)

# =========================
# Paths (ABSOLUTE, SAFE)
# =========================

# Auto-detect data directory relative to project root
BASE_DIR = project_root / "data"
USER_METADATA_DIR = BASE_DIR / "user_metadata"
CONTENT_METADATA_DIR = BASE_DIR / "content_metadata"
CONTENT_FILES_DIR = BASE_DIR / "content_files"


# =========================
# USERS
# =========================

def migrate_users(db):
    print("Starting user migration...")
    user_count = 0
    
    for path in USER_METADATA_DIR.glob("*.json"):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)

            # Navigate to the nested user object
            user_wrapper = data.get("user", {})
            user = user_wrapper.get("user", {})
            stats = user_wrapper.get("stats", {})

            if not user.get("id") or not user.get("uniqueId"):
                print(f"Skipping {path.name}: missing id or uniqueId")
                continue

            user_id = int(user["id"])
            
            if db.get(Influencer, user_id):
                print(f"Skipping {path.name}: influencer already exists")
                continue

            inf = Influencer(
                id=user_id,
                username=user["uniqueId"],
                nickname=user.get("nickname"),
                signature=user.get("signature"),
                language=user.get("language"),
            )
            db.add(inf)

            snap = InfluencerStats(
                influencer_id=user_id,
                follower_count=stats.get("followerCount", 0),
                video_count=stats.get("videoCount", 0),
                heart_count=stats.get("heartCount", 0),
                following_count=stats.get("followingCount", 0),
                snapshot_time=datetime.utcnow(),
            )
            db.add(snap)
            user_count += 1
            
        except Exception as e:
            print(f"Error processing {path.name}: {e}")
            db.rollback()
            continue

    db.commit()
    print(f"Migrated {user_count} users")


# =========================
# VIDEOS
# =========================

def migrate_videos(db):
    print("Starting video migration...")
    video_count = 0
    
    for i, path in enumerate(CONTENT_METADATA_DIR.glob("*.json"), start=1):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)

            vm = data.get("video_metadata", {})
            fm = data.get("file_metadata", {})
            mm = data.get("music_metadata", {})
            am = data.get("author_metadata", {})
            bc = data.get("brand_collab", {})  # May not exist
            hashtags_meta = data.get("hashtags_metadata", [])

            video_id = vm.get("id")
            author_id = am.get("id")

            if not video_id:
                print(f"Skipping {path.name}: missing video_id")
                continue
            
            video_id = int(video_id)
                
            if db.get(Video, video_id):
                print(f"Skipping {path.name}: video already exists")
                continue

            if not author_id:
                print(f"Skipping {path.name}: missing author_id")
                continue
            
            author_id = int(author_id)
                
            if not db.get(Influencer, author_id):
                print(f"Skipping video {video_id}: author {author_id} not found")
                continue

            # Parse time_created from the JSON
            time_created = None
            if vm.get("time_created"):
                try:
                    time_created = datetime.fromisoformat(vm["time_created"].replace('Z', '+00:00'))
                except:
                    time_created = datetime.utcnow()

            video = Video(
                id=video_id,
                author_id=author_id,
                description=vm.get("description"),
                playcount=vm.get("playcount"),
                diggcount=vm.get("diggcount"),
                commentcount=vm.get("commentcount"),
                sharecount=vm.get("sharecount"),
                time_created=time_created,
                is_ad=vm.get("is_ad")
            )
            db.add(video)

            # File metadata - construct path from video_id
            file_path = fm.get("filepath") or fm.get("path")
            if not file_path:
                # Look for the actual MP4 file
                possible_paths = [
                    CONTENT_FILES_DIR / f"tiktok_video_{video_id}.mp4",
                    BASE_DIR / "content_files" / f"tiktok_video_{video_id}.mp4",
                ]
                for p in possible_paths:
                    if p.exists():
                        file_path = str(p)
                        break
                else:
                    file_path = f"data/content_files/tiktok_video_{video_id}.mp4"

            db.add(FileMetadata(
                video_id=video_id,
                duration=fm.get("duration"),
                path=file_path,
                height=fm.get("height"),
                width=fm.get("width"),
                ratio=fm.get("ratio"),
                volume_loudness=fm.get("volume_loudness"),
                volume_peak=fm.get("volume_peak"),
                has_original_audio=fm.get("has_original_audio"),
            ))

            # Music metadata
            if mm and mm.get("id"):
                music_id = int(mm["id"])
                pd = mm.get("precise_duration")
                
                # Extract precise duration value
                precise_duration_value = None
                if pd:
                    if isinstance(pd, dict):
                        precise_duration_value = pd.get("preciseDuration")
                    elif isinstance(pd, (int, float)):
                        precise_duration_value = pd

                music = Music(
                    id=music_id,
                    title=mm.get("title"),
                    author_name=mm.get("author_name"),
                    original=mm.get("original"),
                    precise_duration=precise_duration_value,
                )
                music = db.merge(music)
                db.flush()
                video.music_id = music.id

            # Brand collaborations - SKIP
            # You handle this separately with your existing scripts:
            # 1. export_all_mentions.py
            # 2. apply_brand_decisions.py
            # 3. relabel_currently_organic_videos.py

            # Hashtags - handle both dict and string formats
            for h in hashtags_meta:
                if not h:
                    continue

                # h can be a dict OR a string
                if isinstance(h, dict):
                    label = h.get("name")
                else:
                    label = h

                if not label:
                    continue

                tag = db.query(Hashtag).filter_by(label=label).first()
                if not tag:
                    tag = Hashtag(label=label)
                    db.add(tag)
                    db.flush()

                db.add(VideoHashtag(video_id=video_id, hashtag_id=tag.id))

            video_count += 1
            
            if i % 100 == 0:
                db.commit()
                print(f"Processed {i} files, {video_count} videos migrated")

        except Exception as e:
            print(f"Error processing {path.name}: {e}")
            import traceback
            traceback.print_exc()
            db.rollback()
            continue

    db.commit()
    print(f"Migrated {video_count} videos")


# =========================
# ENTRYPOINT
# =========================

def main():
    db = SessionLocal()
    try:
        print("=" * 50)
        print("Starting migration...")
        print("=" * 50)
        
        migrate_users(db)
        print()
        migrate_videos(db)
        
        print("=" * 50)
        print("Migration completed successfully!")
        print("=" * 50)
    except Exception as e:
        print(f"Fatal error during migration: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()