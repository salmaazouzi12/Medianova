import re
from sqlalchemy.orm import Session

from backend.app.db import SessionLocal
from backend.app.models import Video, VideoBrand, Brand

PATTERNS = {
    "sponsored": [
        r"#ad", r"#sponsored", r"paid partnership",
        r"\bcode\b", r"%", r"promotion", r"offre",
        r"shoulder", r"recipe", r"delice", r"svr",
        r"oppo", r"zynia", r"smartchef", r"reno",
        r"honor", r"@ha tunisia", r"point m",
        r"jumpark soukra", r"koozy\.tn",
        r"blackfriday", r"happy26",r"mall",r"lella cosmetics",r"bon plan",r"note sucrée ",r"travel",r"dunup",r"shoot dayiiii",r"better_than_beauty"
    ],
    "product_review": [
        r"review", r"test", r"unboxing",
        r"avis", r"terre", r"lipoil",r"Link in bio⬆️",r"touche d'or",r"krein",r"maxchips",r"Hair care talks 💆🏼‍♀️"
    ],
    "service_review": [
        r"service", r"experience", r"hotel",
        r"restaurant", r"coffee", r"facial"
    ],
    "event_coverage": [
        r"event", r"launch", r"opening",
        r"festival", r"conference", r"fatales",r"para fendri",r"Baristas X caudalie ",r"caudalie"
        
    ],
}

def infer_type(caption: str) -> str | None:
    caption = caption.lower()
    for collab_type, rules in PATTERNS.items():
        for pattern in rules:
            if re.search(pattern, caption):
                return collab_type
    return None


def relabel_currently_organic_videos():
    db: Session = SessionLocal()
    try:
        updated = 0

        # 🔥 THIS is the real definition of "organic"
        videos = (
            db.query(Video)
            .outerjoin(VideoBrand)
            .filter(VideoBrand.video_id == None)
            .all()
        )

        for video in videos:
            if not video.description:
                continue

            inferred_type = infer_type(video.description)
            if not inferred_type:
                continue

            brand = db.query(Brand).filter_by(name="Inferred").first()
            if not brand:
                brand = Brand(name="Inferred")
                db.add(brand)
                db.flush()

            db.add(VideoBrand(
                video_id=video.id,
                brand_id=brand.id,
                collab_type=inferred_type,
                detected_from="caption"
            ))

            updated += 1

        db.commit()
        print(f"✅ Re-labeled {updated} currently-organic videos")

    finally:
        db.close()


if __name__ == "__main__":
    relabel_currently_organic_videos()
