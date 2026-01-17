import email
from fastapi import APIRouter, Body, FastAPI, Depends, Query, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response, FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
import re
import uuid
from collections import defaultdict
from pathlib import Path
import os
import traceback
from typing import Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO, StringIO
import csv

from backend.app.auth import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    get_current_user
)
from backend.app.models import User
from backend.app.db import Base, engine, get_db
from backend.app.models import (
    Influencer, InfluencerStats,
    Video, FileMetadata, Music,
    Brand, VideoBrand,
    Hashtag, VideoHashtag
)
from backend.app.auth import router as auth_router
from pydantic import BaseModel
from fastapi import Header

# Create tables on startup
Base.metadata.create_all(bind=engine)

# Use absolute path (works reliably in Docker)
AVATARS_DIR = Path("/app/data/avatars")
search_engine = None

# In matchmaker_api.py, REPLACE the CORS section with this:

# ============================================
# FastAPI App Setup
# ============================================
app = FastAPI(title="Influencer Matchmaker API")

# ============================================
# CORS Middleware (MUST BE FIRST)
# ============================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=86400,  # Cache preflight for 24 hours
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

# Include routers - REST OF THE FILE STAYS THE SAME
app.include_router(auth_router)


@app.on_event("startup")
async def startup_event():
    """Load semantic search index on app startup."""
    global search_engine
    
    from pathlib import Path
    index_path = Path("/app/data/semantic_index")
    
    # Ensure the directory exists
    index_path.mkdir(parents=True, exist_ok=True)
    
    if index_path.exists() and any(index_path.iterdir()):
        try:
            # Import here to avoid startup issues
            from backend.app.semantic_search import SemanticSearchEngine
            search_engine = SemanticSearchEngine()
            if search_engine.load_index(str(index_path)):
                print(f"✅ Semantic search index loaded successfully")
                print(f"   Indexed influencers: {len(search_engine.indexed_ids)}")
            else:
                print("⚠️ Semantic search index files found but failed to load")
                search_engine = None
        except ImportError as e:
            print(f"⚠️ Semantic search dependencies not installed: {e}")
            print("   Install with: pip install sentence-transformers faiss-cpu")
            search_engine = None
        except Exception as e:
            print(f"⚠️ Failed to load semantic search index: {e}")
            import traceback
            traceback.print_exc()
            search_engine = None
    else:
        print(f"⚠️ Semantic search index not found or empty at: {index_path}")
        print("   Build index with: python backend/app/scripts/build_search_index.py")
        search_engine = None


@app.get("/")
def root():
    return {"message": "Influencer Matchmaker API is running!"}


def compute_engagement(v: Video) -> float:
    """Compute engagement rate for a video safely."""
    if not v.playcount or v.playcount <= 0:
        return 0.0
    likes = v.diggcount or 0
    comments = v.commentcount or 0
    shares = v.sharecount or 0
    return round((likes + comments + shares) / v.playcount * 100, 2)

def normalize(s: str) -> str:
    return re.sub(r"[\s_]+", " ", s or "").lower()


@app.post("/api/influencers")
def create_influencer(payload: dict, db: Session = Depends(get_db)):
    user = payload.get("user", {})
    stats = payload.get("stats", {})

    if not user.get("id") or not user.get("uniqueId"):
        raise HTTPException(status_code=400, detail="Missing id/uniqueId")

    if db.get(Influencer, user["id"]):
        raise HTTPException(status_code=400, detail="Influencer already exists")

    inf = Influencer(
        id=user["id"],
        username=user["uniqueId"],
        nickname=user.get("nickname"),
        signature=user.get("signature"),
        language=user.get("language"),
    )
    db.add(inf)

    snap = InfluencerStats(
        influencer_id=user["id"],
        follower_count=stats.get("followerCount", 0),
        video_count=stats.get("videoCount", 0),
        heart_count=stats.get("heartCount", 0),
        following_count=stats.get("followingCount", 0),
    )
    db.add(snap)
    db.commit()
    return {"message": f"Influencer {user['uniqueId']} created"}

@app.get("/api/influencers")
def get_influencers(
    min_followers: int = Query(0),
    max_followers: int | None = None,
    sort_by: str | None = "followers",
    db: Session = Depends(get_db)
):
    influencers = db.query(Influencer).all()
    results = []

    for inf in influencers:
        stats = (
            db.query(InfluencerStats)
            .filter_by(influencer_id=inf.id)
            .order_by(InfluencerStats.snapshot_time.desc())
            .first()
        )
        if not stats:
            continue

        followers = stats.follower_count
        if followers < min_followers:
            continue
        if max_followers and followers > max_followers:
            continue

        videos = db.query(Video).filter_by(author_id=inf.id).all()
        rates = [compute_engagement(v) for v in videos if v]
        avg_engagement = round(sum(rates) / len(rates), 2) if rates else 0

        results.append({
            "username": inf.username,
            "nickname": inf.nickname,
            "signature": inf.signature,
            "language": inf.language,
            "followers": followers,
            "following": stats.following_count,
            "heartCount": stats.heart_count,
            "videoCount": stats.video_count,
            "average_engagement_rate": avg_engagement,
            "videos": [
                {
                    "id": str(v.id),
                    "description": v.description,
                    "views": v.playcount,
                    "likes": v.diggcount,
                    "comments": v.commentcount,
                    "shares": v.sharecount,
                    "engagement_rate": compute_engagement(v),
                }
                for v in videos
            ],
        })

    if sort_by == "followers":
        results.sort(key=lambda x: x["followers"], reverse=True)
    elif sort_by == "heartCount":
        results.sort(key=lambda x: x["heartCount"], reverse=True)
    elif sort_by == "videoCount":
        results.sort(key=lambda x: x["videoCount"], reverse=True)
    elif sort_by == "average_engagement_rate":
        results.sort(key=lambda x: x["average_engagement_rate"], reverse=True)

    return results

@app.get("/api/influencers/{username}")
def get_influencer(username: str, db: Session = Depends(get_db)):
    inf = db.query(Influencer).filter_by(username=username).first()
    if not inf:
        raise HTTPException(status_code=404, detail="Influencer not found")

    stats = (
        db.query(InfluencerStats)
        .filter_by(influencer_id=inf.id)
        .order_by(InfluencerStats.snapshot_time.desc())
        .first()
    )

    videos = db.query(Video).filter_by(author_id=inf.id).all()
    rates = [compute_engagement(v) for v in videos]
    avg_engagement = round(sum(rates) / len(rates), 2) if rates else 0

    return {
        "username": inf.username,
        "nickname": inf.nickname,
        "signature": inf.signature,
        "followers": stats.follower_count if stats else 0,
        "following": stats.following_count if stats else 0,
        "hearts": stats.heart_count if stats else 0,
        "video_count": stats.video_count if stats else 0,
        "average_engagement_rate": avg_engagement,
        "videos": [
            {
                "id": str(v.id),
                "description": v.description,
                "views": v.playcount,
                "likes": v.diggcount,
                "comments": v.commentcount,
                "shares": v.sharecount,
                "engagement_rate": compute_engagement(v),
                "duration": v.file.duration if v.file else None,
                "brands": [
                    {
                        "name": vb.brand.name,
                        "collab_type": vb.collab_type,
                        "detected_from": vb.detected_from,
                    }
                    for vb in v.brands
                ],
                "hashtags": [vh.hashtag.label for vh in v.hashtags],
                "music": {
                    "id": v.music.id if v.music else None,
                    "title": v.music.title if v.music else None,
                    "author_name": v.music.author_name if v.music else None,
                },
            }
            for v in videos
        ],
    }

@app.get("/api/influencers/{username}/card")
def get_influencer_card(username: str, db: Session = Depends(get_db)):
    inf = db.query(Influencer).filter_by(username=username).first()
    if not inf:
        return {"error": "User not found"}

    stats = (
        db.query(InfluencerStats)
        .filter_by(influencer_id=inf.id)
        .order_by(InfluencerStats.snapshot_time.desc())
        .first()
    )
    top_videos = (
        db.query(Video)
        .filter_by(author_id=inf.id)
        .order_by(Video.playcount.desc())
        .limit(3)
        .all()
    )

    return {
        "username": inf.username,
        "nickname": inf.nickname,
        "signature": inf.signature,
        "followers": stats.follower_count if stats else 0,
        "following": stats.following_count if stats else 0,
        "hearts": stats.heart_count if stats else 0,
        "video_count": stats.video_count if stats else 0,
        "top_videos": [
            {
                "id": str(v.id),
                "description": v.description,
                "views": v.playcount,
                "likes": v.diggcount,
                "comments": v.commentcount,
                "shares": v.sharecount,
                "duration": v.file.duration if v.file else None,
                "hashtags": [vh.hashtag.label for vh in v.hashtags],
                "music": {
                    "id": v.music.id if v.music else None,
                    "title": v.music.title if v.music else None,
                    "author_name": v.music.author_name if v.music else None,
                },
            }
            for v in top_videos
        ],
    }

@app.put("/api/influencers/{username}")
def update_influencer(username: str, updates: dict, db: Session = Depends(get_db)):
    inf = db.query(Influencer).filter_by(username=username).first()
    if not inf:
        raise HTTPException(status_code=404, detail="Influencer not found")

    for key in ("nickname", "signature", "language"):
        if key in updates:
            setattr(inf, key, updates[key])

    stats = updates.get("stats")
    if stats:
        snap = InfluencerStats(
            influencer_id=inf.id,
            follower_count=stats.get("followerCount", 0),
            video_count=stats.get("videoCount", 0),
            heart_count=stats.get("heartCount", 0),
            following_count=stats.get("followingCount", 0),
        )
        db.add(snap)

    db.commit()
    return {"message": f"Influencer {username} updated successfully"}

@app.delete("/api/influencers/{username}")
def delete_influencer(username: str, db: Session = Depends(get_db)):
    inf = db.query(Influencer).filter_by(username=username).first()
    if not inf:
        raise HTTPException(status_code=404, detail="Influencer not found")

    videos = db.query(Video).filter_by(author_id=inf.id).all()
    for v in videos:
        for vb in v.brands:
            db.delete(vb)
        for vh in v.hashtags:
            db.delete(vh)
        if v.file:
            db.delete(v.file)
        db.delete(v)

    db.query(InfluencerStats).filter_by(influencer_id=inf.id).delete()
    db.delete(inf)
    db.commit()
    return {"message": f"Influencer {username} deleted successfully"}


@app.post("/api/videos")
def create_video(payload: dict, db: Session = Depends(get_db)):
    vm = payload.get("video_metadata", {})
    fm = payload.get("file_metadata", {})
    mm = payload.get("music_metadata", {})
    am = payload.get("author_metadata", {})
    bc = payload.get("brand_collab", {})
    hashtags = payload.get("hashtags_metadata", [])

    if not vm.get("id"):
        raise HTTPException(status_code=400, detail="Missing video_id")

    if db.get(Video, vm["id"]):
        raise HTTPException(status_code=400, detail="Video already exists")

    video = Video(
        id=vm["id"],
        author_id=am.get("id"),
        description=vm.get("description"),
        playcount=vm.get("playcount"),
        diggcount=vm.get("diggcount"),
        commentcount=vm.get("commentcount"),
        sharecount=vm.get("sharecount"),
        time_created=datetime.utcnow(),
    )
    db.add(video)

    file = FileMetadata(
        video_id=vm["id"],
        duration=fm.get("duration"),
        path=fm.get("path"),
        height=fm.get("height"),
        width=fm.get("width"),
        ratio=fm.get("ratio"),
        volume_loudness=fm.get("volume_loudness"),
        volume_peak=fm.get("volume_peak"),
        has_original_audio=fm.get("has_original_audio"),
    )
    db.add(file)

    if mm and mm.get("id"):
        music = Music(
            id=mm.get("id"),
            title=mm.get("title"),
            author_name=mm.get("author_name"),
            original=mm.get("original"),
            precise_duration=mm.get("precise_duration"),
        )
        db.merge(music)
        video.music_id = music.id

    for brand_name in bc.get("brands", []):
        if not brand_name:
            continue
        brand = db.query(Brand).filter(func.lower(Brand.name) == brand_name.lower()).first()
        if not brand:
            brand = Brand(name=brand_name)
            db.add(brand)
            db.flush()
        vb = VideoBrand(
            video_id=vm["id"],
            brand_id=brand.id,
            collab_type=bc.get("type"),
            detected_from=bc.get("detected_from"),
        )
        db.add(vb)

    for h in hashtags:
        if not h:
            continue
        ht = db.query(Hashtag).filter(func.lower(Hashtag.label) == h.lower()).first()
        if not ht:
            ht = Hashtag(label=h)
            db.add(ht)
            db.flush()
        vh = VideoHashtag(video_id=vm["id"], hashtag_id=ht.id)
        db.add(vh)

    db.commit()
    return {"message": f"Video {vm['id']} created"}

@app.get("/api/videos/{video_id}")
def get_video(video_id: str, db: Session = Depends(get_db)):
    video = db.query(Video).filter_by(id=video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    return {
        "id": str(video.id),
        "author_id": video.author_id,
        "description": video.description,
        "playcount": video.playcount,
        "likes": video.diggcount,
        "comments": video.commentcount,
        "shares": video.sharecount,
        "engagement_rate": compute_engagement(video),
        "file": {
            "duration": video.file.duration if video.file else None,
            "path": video.file.path if video.file else None,
            "height": video.file.height if video.file else None,
            "width": video.file.width if video.file else None,
            "ratio": video.file.ratio if video.file else None,
        },
        "music": {
            "id": video.music.id if video.music else None,
            "title": video.music.title if video.music else None,
            "author_name": video.music.author_name if video.music else None,
        },
        "brands": [
            {
                "name": vb.brand.name,
                "collab_type": vb.collab_type,
                "detected_from": vb.detected_from,
            }
            for vb in video.brands
        ],
        "hashtags": [vh.hashtag.label for vh in video.hashtags],
    }

@app.put("/api/videos/{video_id}")
def update_video(video_id: str, updates: dict, db: Session = Depends(get_db)):
    video = db.query(Video).filter_by(id=video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    for key in ("description", "playcount", "diggcount", "commentcount", "sharecount", "is_ad"):
        if key in updates:
            setattr(video, key, updates[key])

    fm = updates.get("file_metadata")
    if fm:
        if not video.file:
            video.file = FileMetadata(video_id=video.id)
        for k in ("duration", "path", "height", "width", "ratio", "volume_loudness", "volume_peak", "has_original_audio"):
            if k in fm:
                setattr(video.file, k, fm[k])

    db.commit()
    return {"message": f"Video {video_id} updated successfully"}

@app.delete("/api/videos/{video_id}")
def delete_video(video_id: str, db: Session = Depends(get_db)):
    video = db.query(Video).filter_by(id=video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    for vb in video.brands:
        db.delete(vb)
    for vh in video.hashtags:
        db.delete(vh)
    if video.file:
        db.delete(video.file)

    db.delete(video)
    db.commit()
    return {"message": f"Video {video_id} deleted successfully"}


@app.get("/api/search")
def keyword_search(
    q: str = Query(..., description="Keyword across bios, captions, hashtags"),
    max_results: int = Query(30, description="Maximum number of results"),
    db: Session = Depends(get_db)
):
    q_lower = f"%{q.lower()}%"
    results = []

    users = (
        db.query(Influencer)
        .filter(
            func.lower(Influencer.username).like(q_lower) |
            func.lower(Influencer.signature).like(q_lower)
        ).all()
    )
    for u in users:
        stats = (
            db.query(InfluencerStats)
            .filter_by(influencer_id=u.id)
            .order_by(InfluencerStats.snapshot_time.desc())
            .first()
        )
        results.append({
            "type": "user",
            "username": u.username,
            "nickname": u.nickname,
            "bio": u.signature,
            "followers": stats.follower_count if stats else 0,
        })

    videos = (
        db.query(Video)
        .filter(func.lower(Video.description).like(q_lower))
        .all()
    )
    for v in videos:
        results.append({
            "type": "video",
            "id": str(v.id),
            "caption": v.description,
            "likes": v.diggcount or 0,
            "views": v.playcount or 0,
            "author": db.query(Influencer).get(v.author_id).username if v.author_id else None,
        })

    tags = (
        db.query(Hashtag)
        .filter(func.lower(Hashtag.label).like(q_lower))
        .all()
    )
    for t in tags:
        vlinks = db.query(VideoHashtag).filter_by(hashtag_id=t.id).all()
        for link in vlinks:
            v = db.query(Video).get(link.video_id)
            if not v:
                continue
            results.append({
                "type": "video",
                "id": str(v.id),
                "caption": v.description,
                "likes": v.diggcount or 0,
                "views": v.playcount or 0,
                "author": db.query(Influencer).get(v.author_id).username if v.author_id else None,
            })

    return {"query": q, "results": results[:max_results]}


@app.get("/api/brands/{brand}/compare")
def compare_influencers_for_brand(brand: str, db: Session = Depends(get_db)):
    brand_q = f"%{brand.lower()}%"
    brands = db.query(Brand).filter(func.lower(Brand.name).like(brand_q)).all()
    if not brands:
        return []

    brand_ids = [b.id for b in brands]
    vbs = db.query(VideoBrand).filter(VideoBrand.brand_id.in_(brand_ids)).all()

    summary = defaultdict(lambda: {
        "author": None,
        "videos": 0,
        "total_engagement": 0.0,
        "types": defaultdict(int),
        "detected_from": defaultdict(int)
    })

    for vb in vbs:
        v = db.query(Video).get(vb.video_id)
        if not v:
            continue
        inf = db.query(Influencer).get(v.author_id) if v.author_id else None
        if not inf:
            continue

        engagement = compute_engagement(v)
        entry = summary[inf.username]
        entry["author"] = inf.username
        entry["videos"] += 1
        entry["total_engagement"] += engagement
        if vb.collab_type:
            entry["types"][vb.collab_type] += 1
        if vb.detected_from:
            entry["detected_from"][vb.detected_from] += 1

    return [
        {
            "author": s["author"],
            "video_count": s["videos"],
            "avg_engagement_rate": round(s["total_engagement"] / s["videos"], 2) if s["videos"] else 0,
            "collab_types": dict(s["types"]),
            "detection_sources": dict(s["detected_from"]),
        }
        for s in summary.values()
    ]

@app.get("/api/brands/method-comparison")
def compare_caption_vs_video(db: Session = Depends(get_db)):
    caption_engagement = []
    video_engagement = []

    vbs = db.query(VideoBrand).all()
    for vb in vbs:
        v = db.query(Video).get(vb.video_id)
        if not v:
            continue
        rate = compute_engagement(v)
        if vb.detected_from == "caption":
            caption_engagement.append(rate)
        elif vb.detected_from == "video":
            video_engagement.append(rate)

    def avg(lst): return round(sum(lst) / len(lst), 2) if lst else 0

    return {
        "caption": {"count": len(caption_engagement), "avg_engagement_rate": avg(caption_engagement)},
        "video": {"count": len(video_engagement), "avg_engagement_rate": avg(video_engagement)},
    }


@app.get("/api/labels/search")
def search_by_label(
    keyword: str = Query(..., description="Keyword to search in diversification labels"),
    db: Session = Depends(get_db)
):
    keyword_q = f"%{keyword.lower()}%"
    tags = db.query(Hashtag).filter(func.lower(Hashtag.label).like(keyword_q)).all()
    if not tags:
        return {"query": keyword, "results": []}

    results = []
    for tag in tags:
        links = db.query(VideoHashtag).filter_by(hashtag_id=tag.id).all()
        for link in links:
            v = db.query(Video).get(link.video_id)
            if not v:
                continue
            inf = db.query(Influencer).get(v.author_id) if v.author_id else None
            results.append({
                "video_id": str(v.id),
                "author": inf.username if inf else None,
                "caption": v.description,
                "labels": [tag.label],
                "brands": [vb.brand.name for vb in v.brands],
                "collab_type": v.brands[0].collab_type if v.brands else None,
            })

    return {"query": keyword, "results": results}


@app.get("/api/videos/{video_id}/stream")
async def get_video_stream(
    video_id: str,
    range: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Serve video files with proper streaming support and CORS headers.
    Supports byte-range requests for efficient streaming.
    """
    try:
        print(f"🎬 [VIDEO STREAM] Request for video_id: {video_id}")
        print(f"   [VIDEO STREAM] Range header: {range}")
        
        try:
            video_id_int = int(video_id)
            video = db.query(Video).filter(Video.id == video_id_int).first()
        except ValueError:
            video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            print(f"❌ [VIDEO STREAM] Video {video_id} not found")
            raise HTTPException(status_code=404, detail=f"Video {video_id} not found")
        
        print(f"✅ [VIDEO STREAM] Found video: {video.id}")
        
        file_meta = db.query(FileMetadata).filter_by(video_id=video.id).first()
        if not file_meta or not file_meta.path:
            print(f"❌ [VIDEO STREAM] No file metadata for video {video.id}")
            raise HTTPException(status_code=404, detail="Video file metadata not found")
        
        print(f"📁 [VIDEO STREAM] File path from DB: {file_meta.path}")

        file_path = None
        possible_locations = [
            file_meta.path,
            f"/app/{file_meta.path}",
            f"./{file_meta.path}",
            f"backend/{file_meta.path}",
            f"videos/{file_meta.path}",
            f"data/videos/{file_meta.path}",
        ]

        for location in possible_locations:
            if os.path.exists(location):
                file_path = location
                print(f"✅ [VIDEO STREAM] Found file at: {location}")
                break

        if not file_path:
            print(f" [VIDEO STREAM] File not found in any location. Tried: {possible_locations}")
            raise HTTPException(status_code=404, detail="Video file not found on disk")

        file_size = os.path.getsize(file_path)
        print(f"📊 [VIDEO STREAM] File size: {file_size} bytes ({file_size / (1024*1024):.2f} MB)")
        
        if file_size == 0:
            print(f"⚠️ [VIDEO STREAM] File is empty (0 bytes)")
        
        mime_type = "video/mp4"
        if file_path.lower().endswith('.webm'):
            mime_type = "video/webm"
        elif file_path.lower().endswith('.ogg') or file_path.lower().endswith('.ogv'):
            mime_type = "video/ogg"
        
        print(f"📄 [VIDEO STREAM] MIME type: {mime_type}")
        
        start = 0
        end = file_size - 1
        chunk_size = 1024 * 1024
        
        if range:
            range_header = range.replace("bytes=", "").split("-")
            start = int(range_header[0])
            if range_header[1]:
                end = int(range_header[1])
            else:
                end = min(start + chunk_size, file_size - 1)
            length = end - start + 1
            
            print(f"📦 [VIDEO STREAM] Range request: {start}-{end} (length: {length})")
            
            async def range_stream():
                with open(file_path, "rb") as f:
                    f.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk_size = min(8192, remaining)
                        data = f.read(chunk_size)
                        if not data:
                            break
                        remaining -= len(data)
                        yield data
            
            headers = {
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Content-Length": str(length),
                "Content-Type": mime_type,
                "Accept-Ranges": "bytes",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
                "Access-Control-Allow-Headers": "Range",
                "Access-Control-Expose-Headers": "Content-Range, Content-Length, Accept-Ranges",
                "Cache-Control": "public, max-age=31536000",
            }
            
            return StreamingResponse(
                range_stream(),
                status_code=206,
                headers=headers,
                media_type=mime_type
            )
        
        print(f" [VIDEO STREAM] Serving full file")
        
        headers = {
            "Content-Length": str(file_size),
            "Content-Type": mime_type,
            "Accept-Ranges": "bytes",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
            "Access-Control-Allow-Headers": "Range, Content-Type",
            "Access-Control-Expose-Headers": "Content-Length, Content-Range, Accept-Ranges",
            "Cache-Control": "public, max-age=31536000",
        }
        
        return FileResponse(
            path=file_path,
            media_type=mime_type,
            filename=f"video_{video.id}.mp4",
            headers=headers
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f" [VIDEO STREAM] CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Video streaming error: {str(e)}")

@app.head("/api/videos/{video_id}/stream")
async def head_video_stream(
    video_id: str,
    db: Session = Depends(get_db)
):
    """
    Handle HEAD requests for video streaming endpoint.
    Responds with the headers that GET would send but no body.
    """
    try:
        video_id_int = int(video_id)
        video = db.query(Video).filter(Video.id == video_id_int).first()
    except ValueError:
        video = db.query(Video).filter(Video.id == video_id).first()
    
    if not video:
        raise HTTPException(status_code=404, detail=f"Video {video_id} not found")
    
    file_meta = db.query(FileMetadata).filter_by(video_id=video.id).first()
    if not file_meta or not file_meta.path:
        raise HTTPException(status_code=404, detail="Video file metadata not found")
    
    file_path = None
    possible_locations = [
        file_meta.path,
        f"/app/{file_meta.path}",
        f"./{file_meta.path}",
        f"backend/{file_meta.path}",
        f"videos/{file_meta.path}",
        f"data/videos/{file_meta.path}",
    ]
    
    for location in possible_locations:
        if os.path.exists(location):
            file_path = location
            break
    
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Video file not found on disk")
    
    file_size = os.path.getsize(file_path)
    
    headers = {
        "Content-Length": str(file_size),
        "Accept-Ranges": "bytes",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
        "Access-Control-Allow-Headers": "Range, Content-Type",
        "Access-Control-Expose-Headers": "Content-Length, Content-Range, Accept-Ranges",
        "Cache-Control": "public, max-age=31536000",
    }
    
    return Response(status_code=200, headers=headers)

@app.options("/api/videos/{video_id}/stream")
async def options_video_stream():
    """Handle CORS preflight requests for video endpoint"""
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
            "Access-Control-Allow-Headers": "Range, Content-Type",
            "Access-Control-Max-Age": "86400",
        }
    )

# ============================================
# Video List Endpoint
# ============================================
@app.get("/api/videos")
def get_all_videos(db: Session = Depends(get_db)):
    videos = db.query(Video).all()
    results = []

    for v in videos:
        try:
            author = db.query(Influencer).filter_by(id=v.author_id).first()
            author_name = author.username if author else "Unknown"

            playcount = v.playcount or 0
            engagement_rate = (
                ((v.diggcount or 0) + (v.commentcount or 0) + (v.sharecount or 0)) / playcount * 100
            ) if playcount > 0 else 0

            results.append({
                "id": str(v.id),
                "caption": v.description or "No description",
                "views": playcount,
                "likes": v.diggcount or 0,
                "comments": v.commentcount or 0,
                "shares": v.sharecount or 0,
                "author": author_name,
                "hashtags": [vh.hashtag.label for vh in v.hashtags] if v.hashtags else [],
                "brands": [vb.brand.name for vb in v.brands] if v.brands else [],
                "duration": v.file.duration if v.file else None,
                "engagement_rate": round(engagement_rate, 2),
            })
        except Exception as e:
            print(f"Error mapping video {v.id}: {e}")
            continue

    return results

# ============================================
# Avatar Endpoints
# ============================================
@app.get("/api/avatars/{username}")
async def get_avatar(username: str):
    """
    Serve avatar image for a given username.
    Example: GET /api/avatars/_marwa_agrebi_
    """
    # Try different image extensions
    for ext in ['.jpg', '.jpeg', '.png']:
        avatar_path = AVATARS_DIR / f"{username}{ext}"
        if avatar_path.exists():
            return FileResponse(
                avatar_path,
                media_type=f"image/{ext[1:]}",
                headers={
                    "Cache-Control": "public, max-age=86400",
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET, OPTIONS",
                    "Access-Control-Allow-Headers": "*",
                }
            )
    
    raise HTTPException(status_code=404, detail=f"Avatar not found for {username}")

@app.options("/api/avatars/{username}")
async def options_avatar():
    """Handle CORS preflight requests for avatar endpoint"""
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "Access-Control-Max-Age": "86400",
        }
    )

# ============================================
# Semantic Search Endpoints
# ============================================
@app.get("/api/search/semantic")
def semantic_search(
    q: str = Query(..., description="Natural language search query", min_length=3),
    top_k: int = Query(10, ge=1, le=50, description="Number of results"),
    min_followers: int = Query(0, ge=0),
    max_followers: Optional[int] = Query(None, ge=0),
    min_engagement: float = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    if not search_engine or not search_engine.is_loaded():
        raise HTTPException(
            status_code=503,
            detail="Semantic search not available. Please run: python backend/app/scripts/build_search_index.py"
        )
    
    try:
        results = search_engine.search_influencers(
            query=q,
            top_k=top_k,
            min_followers=min_followers,
            max_followers=max_followers,
            min_engagement=min_engagement
        )
        
        return {
            "query": q,
            "results": [
                {
                    **r['influencer'],
                    "match_score": round(r['similarity_score'] * 100, 2),
                    "rank": r['rank']
                }
                for r in results
            ],
            "total": len(results),
            "search_type": "semantic"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.get("/api/influencers/{username}/similar")
def find_similar_influencers(
    username: str,
    top_k: int = Query(5, ge=1, le=20, description="Number of similar influencers"),
    db: Session = Depends(get_db)
):
    if not search_engine or not search_engine.is_loaded():
        raise HTTPException(
            status_code=503,
            detail="Semantic search not available. Please run: python backend/app/scripts/build_search_index.py"
        )
    
    
    inf = db.query(Influencer).filter_by(username=username).first()
    if not inf:
        raise HTTPException(status_code=404, detail=f"Influencer '{username}' not found")
    
    try:
        results = search_engine.find_similar_influencers(username, top_k=top_k)
        
        return {
            "reference_influencer": username,
            "similar_influencers": [
                {
                    **r['influencer'],
                    "similarity_score": round(r['similarity_score'] * 100, 2),
                    "rank": r['rank']
                }
                for r in results
            ],
            "total": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.get("/api/search/status")
def search_status():
    if not search_engine:
        return {
            "status": "not_initialized",
            "message": "Semantic search is not available",
            "action": "Run: python backend/app/scripts/build_search_index.py"
        }
    
    if not search_engine.is_loaded():
        return {
            "status": "not_loaded",
            "message": "Search index is not loaded",
            "action": "Run: python backend/app/scripts/build_search_index.py"
        }
    
    return {
        "status": "ready",
        "indexed_count": len(search_engine.indexed_ids),
        "embedding_dimension": search_engine.dimension,
        "message": "Semantic search is ready"
    }

@app.get("/api/search/test")
def test_semantic_search():
    """Test if semantic search is working."""
    if not search_engine or not search_engine.is_loaded():
        return {
            "status": "not_ready",
            "message": "Semantic search index not loaded",
            "action": "Run: python backend/app/scripts/build_search_index.py"
        }
    
    try:
        # Try a simple search
        results = search_engine.search_influencers("test", top_k=1)
        return {
            "status": "working",
            "indexed_influencers": len(search_engine.indexed_ids),
            "test_results": len(results),
            "message": "Semantic search is working correctly"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Search test failed: {str(e)}"
        }

@app.post("/api/search/rebuild-index")
def rebuild_search_index(db: Session = Depends(get_db)):
    try:
        # Import the builder directly
        from backend.app.semantic_search import SemanticSearchEngine
        from backend.app.scripts.build_search_index import SemanticIndexBuilder
        
        builder = SemanticIndexBuilder(db)
        builder.build_index()
        
        # Reload the index
        global search_engine
        search_engine = SemanticSearchEngine()
        index_path = Path("/app/data/semantic_index")
        if search_engine.load_index(str(index_path)):
            return {
                "message": "Search index rebuilt and reloaded successfully",
                "indexed_influencers": len(search_engine.indexed_ids),
                "status": "success"
            }
        else:
            return {
                "message": "Index rebuilt but failed to reload",
                "status": "warning"
            }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to rebuild index: {str(e)}")

# ============================================
# Export Endpoints
# ============================================
@app.post("/api/export/pitch-deck")
def generate_pitch_deck(
    payload: dict,
    db: Session = Depends(get_db)
):
    usernames = payload.get("usernames", [])
    brand_name = payload.get("brand_name", "Brand")
    campaign_name = payload.get("campaign_name", "Campaign Proposal")
    agency_name = payload.get("agency_name", "Your Agency")
    notes = payload.get("notes", "")
    
    if not usernames:
        raise HTTPException(status_code=400, detail="No influencers selected")
    
    influencers_data = []
    for username in usernames:
        inf = db.query(Influencer).filter_by(username=username).first()
        if not inf:
            continue
        
        stats = (
            db.query(InfluencerStats)
            .filter_by(influencer_id=inf.id)
            .order_by(InfluencerStats.snapshot_time.desc())
            .first()
        )
        
        videos = db.query(Video).filter_by(author_id=inf.id).limit(10).all()
        
        # Calculate engagement
        engagement_rates = []
        for v in videos:
            if v.playcount and v.playcount > 0:
                rate = ((v.diggcount or 0) + (v.commentcount or 0) + (v.sharecount or 0)) / v.playcount * 100
                engagement_rates.append(rate)
        
        avg_engagement = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0
        
        influencers_data.append({
            "username": inf.username,
            "nickname": inf.nickname,
            "signature": inf.signature,
            "followers": stats.follower_count if stats else 0,
            "following": stats.following_count if stats else 0,
            "video_count": len(videos),
            "avg_engagement": round(avg_engagement, 2),
            "hearts": stats.heart_count if stats else 0,
        })
    
    if not influencers_data:
        raise HTTPException(status_code=404, detail="No valid influencers found")
    
    # Generate PDF
    output_path = Path(f"/tmp/pitch_deck_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    
    pdf = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#9333EA'),
        spaceAfter=30,
        alignment=TA_CENTER,
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#1F2937'),
        spaceAfter=12,
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#4B5563'),
    )
    
    elements.append(Spacer(1, 2 * inch))
    elements.append(Paragraph(f"{agency_name}", title_style))
    elements.append(Spacer(1, 0.3 * inch))
    
    elements.append(Paragraph(f"Influencer Proposal", heading_style))
    elements.append(Paragraph(f"For: {brand_name}", heading_style))
    elements.append(Spacer(1, 0.2 * inch))
    
    elements.append(Paragraph(f"<b>{campaign_name}</b>", body_style))
    elements.append(Spacer(1, 0.1 * inch))
    elements.append(Paragraph(f"Date: {datetime.now().strftime('%B %d, %Y')}", body_style))
    
    elements.append(PageBreak())
    
    elements.append(Paragraph("Executive Summary", title_style))
    elements.append(Spacer(1, 0.2 * inch))
    
    total_followers = sum([inf["followers"] for inf in influencers_data])
    avg_engagement_all = sum([inf["avg_engagement"] for inf in influencers_data]) / len(influencers_data)
    
    summary_data = [
        ["Metric", "Value"],
        ["Selected Creators", str(len(influencers_data))],
        ["Combined Reach", f"{total_followers:,} followers"],
        ["Average Engagement Rate", f"{avg_engagement_all:.2f}%"],
        ["Total Videos", str(sum([inf["video_count"] for inf in influencers_data]))],
    ]
    
    summary_table = Table(summary_data, colWidths=[3 * inch, 3 * inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9333EA')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3 * inch))
    
    if notes:
        elements.append(Paragraph("<b>Campaign Notes:</b>", heading_style))
        elements.append(Paragraph(notes, body_style))
    
    elements.append(PageBreak())
    
    # Creator Profiles
    for idx, inf in enumerate(influencers_data):
        elements.append(Paragraph(f"Creator {idx + 1}: @{inf['username']}", title_style))
        elements.append(Spacer(1, 0.1 * inch))
        
        if inf['nickname']:
            elements.append(Paragraph(f"<b>{inf['nickname']}</b>", heading_style))
        
        if inf['signature']:
            elements.append(Paragraph(inf['signature'], body_style))
            elements.append(Spacer(1, 0.2 * inch))
        
        # Metrics table
        creator_data = [
            ["Metric", "Value"],
            ["Followers", f"{inf['followers']:,}"],
            ["Average Engagement Rate", f"{inf['avg_engagement']:.2f}%"],
            ["Total Videos", str(inf['video_count'])],
            ["Total Hearts", f"{inf['hearts']:,}"],
            ["Following", f"{inf['following']:,}"],
        ]
        
        creator_table = Table(creator_data, colWidths=[2.5 * inch, 2.5 * inch])
        creator_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#EC4899')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.Color(0.95, 0.95, 0.95)),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        elements.append(creator_table)
        
        # Add page break between creators (except last one)
        if idx < len(influencers_data) - 1:
            elements.append(PageBreak())
    
    # Footer Page
    elements.append(PageBreak())
    elements.append(Spacer(1, 3 * inch))
    elements.append(Paragraph("Thank You", title_style))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph(f"Prepared by {agency_name}", heading_style))
    elements.append(Paragraph(f"{datetime.now().strftime('%B %d, %Y')}", body_style))
    
    # Build PDF
    pdf.build(elements)
    
    # Return file
    return FileResponse(
        path=str(output_path),
        media_type="application/pdf",
        filename=f"{campaign_name.replace(' ', '_')}_Pitch_Deck.pdf",
        headers={
            "Content-Disposition": f"attachment; filename={campaign_name.replace(' ', '_')}_Pitch_Deck.pdf"
        }
    )

@app.post("/api/export/csv")
def export_to_csv(
    payload: dict,
    db: Session = Depends(get_db)
):
    """Export selected influencers to CSV."""
    usernames = payload.get("usernames", [])
    
    if not usernames:
        raise HTTPException(status_code=400, detail="No influencers selected")
    
    # Fetch data
    output = StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "Username", "Nickname", "Bio", "Followers", "Following", 
        "Videos", "Hearts", "Avg Engagement Rate"
    ])
    
    for username in usernames:
        inf = db.query(Influencer).filter_by(username=username).first()
        if not inf:
            continue
        
        stats = (
            db.query(InfluencerStats)
            .filter_by(influencer_id=inf.id)
            .order_by(InfluencerStats.snapshot_time.desc())
            .first()
        )
        
        videos = db.query(Video).filter_by(author_id=inf.id).all()
        engagement_rates = []
        for v in videos:
            if v.playcount and v.playcount > 0:
                rate = ((v.diggcount or 0) + (v.commentcount or 0) + (v.sharecount or 0)) / v.playcount * 100
                engagement_rates.append(rate)
        
        avg_engagement = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0
        
        writer.writerow([
            inf.username,
            inf.nickname or "",
            inf.signature or "",
            stats.follower_count if stats else 0,
            stats.following_count if stats else 0,
            len(videos),
            stats.heart_count if stats else 0,
            round(avg_engagement, 2)
        ])
    
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=influencers_export.csv",
            "Access-Control-Allow-Origin": "*",
        }
    )

# ============================================
# Health Check Endpoint
# ============================================
@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}