from sqlalchemy.orm import Session
from backend.app.db import SessionLocal
from backend.app.models import FileMetadata
from pathlib import Path

CONTENT_DIR = Path("/app/data/content_files")

def patch_missing_paths():
    db: Session = SessionLocal()
    try:
        rows = db.query(FileMetadata).filter(
            (FileMetadata.path == None) | (FileMetadata.path == "")
        ).all()

        print(f"🔍 Found {len(rows)} videos with missing paths")

        for row in rows:
            # search ANY mp4 containing the video_id
            matches = list(CONTENT_DIR.glob(f"*{row.video_id}*.mp4"))

            if matches:
                # take the first match
                real_path = matches[0].as_posix().replace("/app/", "")
                row.path = real_path
                print(f"✅ Patched video {row.video_id} → {real_path}")
            else:
                print(f"❌ No MP4 found for video {row.video_id}")

        db.commit()
        print("🎉 Patch complete.")
    finally:
        db.close()

if __name__ == "__main__":
    patch_missing_paths()
