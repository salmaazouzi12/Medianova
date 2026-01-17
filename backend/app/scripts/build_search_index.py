"""
Script to build semantic search index from your database.
Run this periodically to update the search index.

Usage:
    python backend/app/scripts/build_search_index.py
"""

import sys
import os
from pathlib import Path

# Add /app to Python path
sys.path.insert(0, '/app')

print(f"Current directory: {os.getcwd()}")
print(f"Python path: {sys.path}")

# Now import from the correct location
try:
    from backend.app.db import SessionLocal
    from backend.app.models import Influencer, InfluencerStats, Video, Hashtag, VideoHashtag
    from backend.app.semantic_search import SemanticSearchEngine
    from sqlalchemy.orm import Session
    print("✅ All imports successful!")
except ImportError as e:
    print(f"Import error: {e}")
    print("\nTrying alternative import paths...")
    
    # Try alternative imports
    try:
        # Try direct imports
        import importlib.util
        
        # Try to import db.py
        spec = importlib.util.spec_from_file_location("db", "/app/backend/app/db.py")
        db_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(db_module)
        SessionLocal = db_module.SessionLocal
        print("✅ Imported db module")
        
        # Try to import models
        spec = importlib.util.spec_from_file_location("models", "/app/backend/app/models.py")
        models_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(models_module)
        Influencer = models_module.Influencer
        InfluencerStats = models_module.InfluencerStats
        Video = models_module.Video
        Hashtag = models_module.Hashtag
        VideoHashtag = models_module.VideoHashtag
        print("✅ Imported models module")
        
        # Try to import semantic_search
        spec = importlib.util.spec_from_file_location("semantic_search", "/app/backend/app/semantic_search.py")
        semantic_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(semantic_module)
        SemanticSearchEngine = semantic_module.SemanticSearchEngine
        print("✅ Imported semantic_search module")
        
        from sqlalchemy.orm import Session
        
    except Exception as e2:
        print(f"❌ Alternative imports also failed: {e2}")
        print("\nChecking file structure...")
        print(f"Files in /app: {os.listdir('/app')}")
        print(f"Files in /app/backend: {os.listdir('/app/backend')}")
        print(f"Files in /app/backend/app: {os.listdir('/app/backend/app')}")
        sys.exit(1)

class SemanticIndexBuilder:
    def __init__(self, db: Session):
        self.db = db
    
    def compute_engagement(self, v: Video) -> float:
        """Compute engagement rate for a video safely."""
        if not v.playcount or v.playcount <= 0:
            return 0.0
        likes = v.diggcount or 0
        comments = v.commentcount or 0
        shares = v.sharecount or 0
        return round((likes + comments + shares) / v.playcount * 100, 2)
    
    def get_all_influencers_with_data(self):
        """
        Fetch all influencers with their videos, hashtags, and stats.
        Returns data in the format expected by SemanticSearchEngine.
        """
        influencers = self.db.query(Influencer).all()
        results = []
        
        print(f"Processing {len(influencers)} influencers...")
        
        for i, inf in enumerate(influencers, 1):
            if i % 10 == 0:
                print(f"  Processing influencer {i}/{len(influencers)}...")
            
            # Get latest stats
            stats = (
                self.db.query(InfluencerStats)
                .filter_by(influencer_id=inf.id)
                .order_by(InfluencerStats.snapshot_time.desc())
                .first()
            )
            
            # Get videos
            videos = self.db.query(Video).filter_by(author_id=inf.id).all()
            
            # Get all hashtags used
            all_hashtags = []
            for v in videos:
                for vh in v.hashtags:
                    if vh.hashtag and vh.hashtag.label:
                        all_hashtags.append(vh.hashtag.label)
            
            # Remove duplicates
            unique_hashtags = list(set(all_hashtags))
            
            # Calculate average engagement
            engagement_rates = []
            video_data = []
            for v in videos:
                if v.playcount and v.playcount > 0:
                    rate = self.compute_engagement(v)
                    engagement_rates.append(rate)
                
                video_data.append({
                    'id': str(v.id),
                    'description': v.description or "",
                    'views': v.playcount or 0,
                    'likes': v.diggcount or 0,
                })
            
            avg_engagement = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0
            
            # Build influencer data object
            influencer_data = {
                'username': inf.username or "",
                'nickname': inf.nickname or "",
                'signature': inf.signature or "",
                'language': inf.language or "",
                'followers': stats.follower_count if stats else 0,
                'following': stats.following_count if stats else 0,
                'video_count': len(videos),
                'average_engagement_rate': round(avg_engagement, 2),
                'hashtags': unique_hashtags[:10],  # Top 10 hashtags
                'videos': video_data[:5]  # Only include top 5 videos for indexing
            }
            
            results.append(influencer_data)
        
        return results
    
    def build_index(self, model_name: str = "all-MiniLM-L6-v2"):
        """Build the semantic search index."""
        print("🔨 Building semantic search index...")
        
        # Get all influencer data
        influencers = self.get_all_influencers_with_data()
        
        if not influencers:
            print("❌ No influencers found in database!")
            return
        
        print(f"✅ Loaded {len(influencers)} influencers from database")
        
        # Initialize search engine
        search_engine = SemanticSearchEngine(model_name=model_name)
        
        # Build index
        save_path = Path("/app/data/semantic_index")
        search_engine.index_influencers(influencers, save_path=str(save_path))
        
        print("✅ Semantic search index built successfully!")
        print(f"   Saved to: {save_path}")
        
        # Test the index
        print("\n🧪 Testing search...")
        try:
            test_results = search_engine.search_influencers("fashion and lifestyle content", top_k=3)
            print(f"   Test query returned {len(test_results)} results")
            
            if test_results:
                print(f"   Top result: {test_results[0]['influencer']['username']} (score: {test_results[0]['similarity_score']:.3f})")
        except Exception as e:
            print(f"   Test search failed: {e}")

def main():
    """Main function to build the search index."""
    print("=" * 60)
    print("Semantic Search Index Builder")
    print("=" * 60)
    
    # Create data directory if it doesn't exist
    data_dir = Path("/app/data/semantic_index")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Get database session
    db = SessionLocal()
    
    try:
        builder = SemanticIndexBuilder(db)
        builder.build_index()
        print("\n" + "=" * 60)
        print("✅ DONE! The search index is ready to use.")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    main()