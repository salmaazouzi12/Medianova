
import sys
sys.path.insert(0, '/app')
sys.path.insert(0, '/app/backend/app')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import importlib.util

# Load models from matchmaker_api
spec = importlib.util.spec_from_file_location("api", "/app/matchmaker_api.py")
api_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api_module)

Influencer = api_module.Influencer
InfluencerStats = api_module.InfluencerStats
Video = api_module.Video
Hashtag = api_module.Hashtag
VideoHashtag = api_module.VideoHashtag
engine = api_module.engine

from backend.app.semantic_search import SemanticSearchEngine

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class SemanticIndexBuilder:
    def __init__(self, db):
        self.db = db
    
    def get_all_influencers_with_data(self):
        influencers = self.db.query(Influencer).all()
        results = []
        print(f"Processing {len(influencers)} influencers...")
        
        for inf in influencers:
            stats = (
                self.db.query(InfluencerStats)
                .filter_by(influencer_id=inf.id)
                .order_by(InfluencerStats.snapshot_time.desc())
                .first()
            )
            videos = self.db.query(Video).filter_by(author_id=inf.id).all()
            video_ids = [v.id for v in videos]
            
            if video_ids:
                hashtag_links = self.db.query(VideoHashtag).filter(VideoHashtag.video_id.in_(video_ids)).all()
                hashtag_ids = list(set([link.hashtag_id for link in hashtag_links]))
                hashtags = self.db.query(Hashtag).filter(Hashtag.id.in_(hashtag_ids)).all()
            else:
                hashtags = []
            
            engagement_rates = []
            for v in videos:
                if v.playcount and v.playcount > 0:
                    rate = ((v.diggcount or 0) + (v.commentcount or 0) + (v.sharecount or 0)) / v.playcount * 100
                    engagement_rates.append(rate)
            
            avg_engagement = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0
            
            results.append({
                'username': inf.username,
                'nickname': inf.nickname,
                'signature': inf.signature,
                'language': inf.language,
                'followers': stats.follower_count if stats else 0,
                'following': stats.following_count if stats else 0,
                'video_count': len(videos),
                'average_engagement_rate': round(avg_engagement, 2),
                'hashtags': [h.label for h in hashtags],
                'videos': [{'id': str(v.id), 'description': v.description, 'views': v.playcount, 'likes': v.diggcount} for v in videos[:10]]
            })
        return results
    
    def build_index(self):
        print("Building semantic search index...")
        influencers = self.get_all_influencers_with_data()
        
        if not influencers:
            print("No influencers found!")
            return
        
        print(f"Loaded {len(influencers)} influencers")
        search_engine = SemanticSearchEngine()
        search_engine.index_influencers(influencers, save_path="/app/data/semantic_index")
        print("Done! Restart API: docker-compose restart api")

db = SessionLocal()
try:
    builder = SemanticIndexBuilder(db)
    builder.build_index()
finally:
    db.close()
