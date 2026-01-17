import re
import csv
from sqlalchemy.orm import Session

from backend.app.db import SessionLocal
from backend.app.models import Video

MENTION_REGEX = re.compile(r'@([A-Za-z0-9_.]+)')

def export_all_mentions():
    db: Session = SessionLocal()

    try:
        rows = []

        videos = db.query(Video).all()
        for v in videos:
            if not v.description:
                continue

            mentions = set(MENTION_REGEX.findall(v.description))
            for m in mentions:
                rows.append({
                    "video_id": str(v.id),
                    "mention": m,
                    "caption": v.description
                })

        with open("/app/all_mentions.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["video_id", "mention", "caption"]
            )
            writer.writeheader()
            writer.writerows(rows)

        print(f"✅ Exported {len(rows)} mentions to all_mentions.csv")

    finally:
        db.close()

if __name__ == "__main__":
    export_all_mentions()
