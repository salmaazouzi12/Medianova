from sqlalchemy import (
    BigInteger, Integer, String, Text, Boolean, Float, DateTime,
    ForeignKey, Index
)
from sqlalchemy import Column
from datetime import datetime
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime
from .db import Base


# -------------------------
# Influencer + Stats
# -------------------------

class Influencer(Base):
    __tablename__ = "influencers"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    nickname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    signature: Mapped[str | None] = mapped_column(Text, nullable=True)
    language: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    stats: Mapped[list["InfluencerStats"]] = relationship(
        back_populates="influencer",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="InfluencerStats.snapshot_time"
    )

    videos: Mapped[list["Video"]] = relationship(
        back_populates="author",
        lazy="selectin"
    )


class InfluencerStats(Base):
    __tablename__ = "influencer_stats"

    influencer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("influencers.id"), primary_key=True
    )
    snapshot_time: Mapped[datetime] = mapped_column(
        DateTime, primary_key=True, default=datetime.utcnow
    )

    follower_count: Mapped[int] = mapped_column(Integer, nullable=False)
    video_count: Mapped[int] = mapped_column(Integer, nullable=False)
    heart_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    following_count: Mapped[int] = mapped_column(Integer, nullable=False)

    influencer: Mapped["Influencer"] = relationship(back_populates="stats")


# -------------------------
# Video + File + Music
# -------------------------

class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    author_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("influencers.id"), index=True, nullable=False
    )

    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    playcount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    diggcount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    commentcount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sharecount: Mapped[int | None] = mapped_column(Integer, nullable=True)
    time_created: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    is_ad: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    music_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("music.id"), nullable=True
    )

    author: Mapped["Influencer"] = relationship(back_populates="videos")
    file: Mapped["FileMetadata"] = relationship(
        back_populates="video",
        uselist=False,
        cascade="all, delete-orphan"
    )

    music: Mapped["Music"] = relationship(back_populates="videos")

    brands: Mapped[list["VideoBrand"]] = relationship(
        back_populates="video",
        cascade="all, delete-orphan",
        lazy="selectin"
    )

    hashtags: Mapped[list["VideoHashtag"]] = relationship(
        back_populates="video",
        cascade="all, delete-orphan",
        lazy="selectin"
    )


class FileMetadata(Base):
    __tablename__ = "file_metadata"

    video_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("videos.id"), primary_key=True
    )

    duration: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ratio: Mapped[str | None] = mapped_column(String(20), nullable=True)
    volume_loudness: Mapped[float | None] = mapped_column(Float, nullable=True)
    volume_peak: Mapped[float | None] = mapped_column(Float, nullable=True)
    has_original_audio: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    path: Mapped[str | None] = mapped_column(Text, nullable=True)

    video: Mapped["Video"] = relationship(back_populates="file")


class Music(Base):
    __tablename__ = "music"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    author_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    original: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    precise_duration: Mapped[float | None] = mapped_column(Float, nullable=True)

    videos: Mapped[list["Video"]] = relationship(
        back_populates="music",
        lazy="selectin"
    )


# -------------------------
# Brands + Collabs
# -------------------------

class Brand(Base):
    __tablename__ = "brands"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    videos: Mapped[list["VideoBrand"]] = relationship(
        back_populates="brand",
        lazy="selectin"
    )


class VideoBrand(Base):
    __tablename__ = "video_brands"

    video_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("videos.id"), primary_key=True
    )
    brand_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("brands.id"), primary_key=True
    )

    collab_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    detected_from: Mapped[str | None] = mapped_column(String(50), nullable=True)

    video: Mapped["Video"] = relationship(back_populates="brands")
    brand: Mapped["Brand"] = relationship(back_populates="videos")


# -------------------------
# Hashtags
# -------------------------

class Hashtag(Base):
    __tablename__ = "hashtags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    label: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    videos: Mapped[list["VideoHashtag"]] = relationship(
        back_populates="hashtag",
        lazy="selectin"
    )


class VideoHashtag(Base):
    __tablename__ = "video_hashtags"

    video_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("videos.id"), primary_key=True
    )
    hashtag_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("hashtags.id"), primary_key=True
    )

    video: Mapped["Video"] = relationship(back_populates="hashtags")
    hashtag: Mapped["Hashtag"] = relationship(back_populates="videos")
import uuid
class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)

    full_name: Mapped[str | None] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)