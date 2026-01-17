import csv
from sqlalchemy.orm import Session
from sqlalchemy import text

from backend.app.db import SessionLocal
from backend.app.models import Brand

def apply_brand_decisions():
    db: Session = SessionLocal()

    try:
        with open("/app/brand_decisions.csv", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            total_tagged = 0
            
            for row in reader:
                # Handle None values properly
                mention = row.get("mention")
                canonical_brand = row.get("canonical_brand")
                
                # Convert None to empty string before strip()
                if mention is None:
                    mention = ""
                else:
                    mention = mention.strip()
                    
                if canonical_brand is None:
                    canonical_brand = ""
                else:
                    canonical_brand = canonical_brand.strip()
                
                if not mention:
                    continue
                
                brand_name = canonical_brand if canonical_brand else mention.lower().replace(".", "").replace("_", "").replace(" ", "")
                
                print(f"Processing: @{mention} → {brand_name}")

                brand = db.query(Brand).filter_by(name=brand_name).first()
                if not brand:
                    brand = Brand(name=brand_name)
                    db.add(brand)
                    db.flush()

                # Search for @mention in descriptions
                result = db.execute(text("""
                    INSERT INTO video_brands (video_id, brand_id, collab_type, detected_from)
                    SELECT id, :brand_id, 'sponsored', 'manual'
                    FROM videos
                    WHERE description ILIKE :pattern
                    AND id NOT IN (
                        SELECT video_id FROM video_brands WHERE brand_id = :brand_id
                    )
                """), {
                    "brand_id": brand.id,
                    "pattern": f"%@{mention}%"
                })
                
                if result.rowcount > 0:
                    print(f"  ✅ Tagged {result.rowcount} videos")
                    total_tagged += result.rowcount
                else:
                    print(f"  ⚠️ No videos found")

        db.commit()
        print(f"\n🎉 Brand decisions applied! Total videos tagged: {total_tagged}")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    apply_brand_decisions()