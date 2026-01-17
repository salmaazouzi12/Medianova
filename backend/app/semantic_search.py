"""
Semantic Search Service for TikTok Influencer Platform
Uses sentence-transformers for embeddings and FAISS for fast similarity search
"""

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple, Optional
import pickle
from pathlib import Path
import json
import logging
from typing import Optional
logger = logging.getLogger(__name__)

class SemanticSearchEngine:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize semantic search engine.
        
        Args:
            model_name: HuggingFace model name. Options:
                - "all-MiniLM-L6-v2" (fast, 384 dims, good for most use cases)
                - "all-mpnet-base-v2" (slower, 768 dims, more accurate)
                - "paraphrase-multilingual-MiniLM-L12-v2" (supports multiple languages)
        """
        print(f"Loading model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        # FAISS index for fast similarity search
        self.index: Optional[faiss.Index] = None
        
        # Store metadata
        self.id_to_data = {}  # Maps index position to actual data
        self.indexed_ids = []  # Ordered list of IDs
        
        print(f"✅ Model loaded. Embedding dimension: {self.dimension}")
    
    def create_influencer_text(self, influencer: Dict) -> str:
        """
        Create searchable text from influencer data.
        Combines username, bio, top hashtags, and content themes.
        """
        parts = [
            f"Username: {influencer.get('username', '')}",
            f"Nickname: {influencer.get('nickname', '')}",
            f"Bio: {influencer.get('signature', '')}",
        ]
        
        # Add video descriptions (sample)
        if influencer.get('videos'):
            descriptions = [v.get('description', '') for v in influencer['videos'][:5]]
            parts.append(f"Content: {' '.join(descriptions)}")
        
        # Add hashtags
        if influencer.get('hashtags'):
            hashtags = ' '.join(influencer['hashtags'][:10])
            parts.append(f"Topics: {hashtags}")
        
        return ' '.join(parts)
    
    def index_influencers(self, influencers: List[Dict], save_path: str = None):
        """
        Create embeddings for all influencers and build FAISS index.
        
        Args:
            influencers: List of influencer dicts from your API
            save_path: Optional path to save the index
        """
        print(f"Indexing {len(influencers)} influencers...")
        
        texts = []
        ids = []
        
        for inf in influencers:
            text = self.create_influencer_text(inf)
            texts.append(text)
            ids.append(inf['username'])
            self.id_to_data[inf['username']] = inf
        
        # Generate embeddings
        print("Generating embeddings...")
        embeddings = self.model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
        
        # Create FAISS index
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product (cosine similarity)
        self.index.add(embeddings.astype('float32'))
        self.indexed_ids = ids
        
        print(f"✅ Indexed {len(influencers)} influencers")
        
        # Save index
        if save_path:
            self.save_index(save_path)
    
    def search_influencers(
        self, 
        query: str, 
        top_k: int = 10,
        min_followers: int = 0,
        max_followers: Optional[int] = None,
        min_engagement: float = 0
    ) -> List[Dict]:
        """
        Search for influencers using natural language query.
        
        Args:
            query: Natural language search query
            top_k: Number of results to return
            min_followers: Minimum follower count filter
            max_followers: Maximum follower count filter
            min_engagement: Minimum engagement rate filter
        
        Returns:
            List of matching influencers with similarity scores
        """
        if self.index is None or len(self.indexed_ids) == 0:
            raise ValueError("Search index is empty. Please build index first.")
        
        # Generate query embedding
        query_embedding = self.model.encode([query], normalize_embeddings=True)
        
        # Search FAISS index (get more results than needed for filtering)
        search_k = min(top_k * 5, len(self.indexed_ids))
        distances, indices = self.index.search(query_embedding.astype('float32'), search_k)
        
        results = []
        for score, idx in zip(distances[0], indices[0]):
            if idx == -1 or idx >= len(self.indexed_ids):  # FAISS returns -1 for invalid results
                continue
            
            username = self.indexed_ids[idx]
            influencer = self.id_to_data.get(username)
            if not influencer:
                continue
            
            # Apply filters
            followers = influencer.get('followers', 0)
            engagement = influencer.get('average_engagement_rate', 0)
            
            if followers < min_followers:
                continue
            if max_followers and followers > max_followers:
                continue
            if engagement < min_engagement:
                continue
            
            results.append({
                'influencer': influencer,
                'similarity_score': float(score),
                'rank': len(results) + 1
            })
            
            if len(results) >= top_k:
                break
        
        return results
    
    def find_similar_influencers(self, username: str, top_k: int = 5) -> List[Dict]:
        """
        Find influencers similar to a given influencer.
        
        Args:
            username: Username of reference influencer
            top_k: Number of similar influencers to return
        """
        if username not in self.id_to_data:
            return []
        
        # Get the influencer's text
        influencer = self.id_to_data[username]
        text = self.create_influencer_text(influencer)
        
        # Search (exclude the influencer itself)
        results = self.search_influencers(text, top_k=top_k + 1)
        
        # Remove the influencer itself from results
        return [r for r in results if r['influencer']['username'] != username][:top_k]
    
    def save_index(self, save_path: str):
        """Save FAISS index and metadata to disk."""
        save_path = Path(save_path)
        save_path.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        if self.index:
            faiss.write_index(self.index, str(save_path / "index.faiss"))
        
        # Save metadata
        with open(save_path / "metadata.pkl", "wb") as f:
            pickle.dump({
                'id_to_data': self.id_to_data,
                'indexed_ids': self.indexed_ids,
                'dimension': self.dimension
            }, f)
        
        print(f"✅ Index saved to {save_path}")
    
    def load_index(self, save_path: str):
        """Load FAISS index and metadata from disk."""
        save_path = Path(save_path)
        
        if not save_path.exists():
            print(f"⚠️ Index path {save_path} does not exist")
            return False
        
        try:
            # Load FAISS index
            index_path = save_path / "index.faiss"
            if index_path.exists():
                self.index = faiss.read_index(str(index_path))
            else:
                print(f"⚠️ FAISS index file not found at {index_path}")
                return False
            
            # Load metadata
            metadata_path = save_path / "metadata.pkl"
            if metadata_path.exists():
                with open(metadata_path, "rb") as f:
                    data = pickle.load(f)
                    self.id_to_data = data['id_to_data']
                    self.indexed_ids = data['indexed_ids']
                    self.dimension = data['dimension']
            else:
                print(f"⚠️ Metadata file not found at {metadata_path}")
                return False
            
            print(f"✅ Index loaded from {save_path}")
            print(f"   Indexed influencers: {len(self.indexed_ids)}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to load index: {e}")
            return False
    
    def is_loaded(self) -> bool:
        """Check if index is loaded and ready."""
        return self.index is not None and len(self.indexed_ids) > 0