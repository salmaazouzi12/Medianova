from sqlalchemy.orm import Session
from backend.app.db import SessionLocal
from backend.app.models import FileMetadata
from pathlib import Path

def patch_missing_paths():
    db: Session = SessionLocal()
    try:
        rows = db.query(FileMetadata).filter(
            (FileMetadata.path == None) | (FileMetadata.path == "")
        ).all()

        for row in rows:
            fallback_path = f"data/content_files/tiktok_video_{row.video_id}.mp4"
            if Path(fallback_path).exists():
                row.path = fallback_path
                print(f"✅ Patched video {row.video_id}")
            else:
                print(f"⚠️ File not found for video {row.video_id}")

        db.commit()
        print("🎉 Patch complete.")
    finally:
        db.close()

if __name__ == "__main__":
    patch_missing_paths()