from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.models import Influencer, InfluencerStats, Video, FileMetadata, Music, Brand, VideoBrand, Hashtag, VideoHashtag
from datetime import datetime

router = APIRouter(prefix="/api", tags=["Database"])
