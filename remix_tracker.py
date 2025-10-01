#!/usr/bin/env python3
"""
Remix Tracker for Paragraph Posts
Tracks remixing activity and viral content patterns
"""

import sqlite3
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass
import networkx as nx

@dataclass
class RemixData:
    """Remix relationship data"""
    original_post_id: str
    remix_post_id: str
    remix_author: str
    original_author: str
    remix_date: datetime
    remix_type: str  # quote, response, thread, derivative
    engagement_boost: float  # engagement increase for original
    
class RemixTracker:
    """Track and analyze remixing patterns on Paragraph"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.init_remix_tables()
        
    def init_remix_tables(self):
        """Initialize remix tracking tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Remix relationships table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS remixes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_post_id TEXT,
            remix_post_id TEXT,
            original_author TEXT,
            remix_author TEXT,
            remix_date TIMESTAMP,
            remix_type TEXT,
            engagement_boost REAL,
            similarity_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(original_post_id, remix_post_id)
        )
        ''')
        
        # Viral content tracking
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS viral_content (
            post_id TEXT PRIMARY KEY,
            viral_score REAL,
            remix_count INTEGER,
            engagement_velocity REAL,
            peak_date TIMESTAMP,
            decay_rate REAL,
            influence_network_size INTEGER
        )
        ''')
        
        # Content genealogy (tracks content evolution)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS content_genealogy (
            post_id TEXT,
            ancestor_id TEXT,
            generation INTEGER,
            branch_factor REAL,
            PRIMARY KEY (post_id, ancestor_id)
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def detect_remixes(self, lookback_days: int = 30):
        """Detect remix relationships in recent posts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get recent posts
        cursor.execute("""
        SELECT transaction_id, title, content, author_wallet, author_handle, published_at
        FROM posts 
        WHERE published_at > datetime('now', '-{} days')
        ORDER BY published_at DESC
        """.format(lookback_days))
        
        recent_posts = cursor.fetchall()
        
        print(f"🔍 Analyzing {len(recent_posts)} posts for remix patterns...")
        
        remix_count = 0
        
        for post in recent_posts:
            post_id, title, content, author, handle, date = post
            
            # Find potential original posts this might be remixing
            remixes = self.find_remix_candidates(post_id, title, content, author, date, cursor)
            
            for remix in remixes:
                self.save_remix_relationship(remix)
                remix_count += 1
        
        conn.close()
        print(f"✅ Found {remix_count} remix relationships")
        
    def find_remix_candidates(self, post_id: str, title: str, content: str, 
                            author: str, date: str, cursor) -> List[RemixData]:
        """Find posts that this post might be remixing"""
        remixes = []
        
        # Look for posts published before this one
        cursor.execute("""
        SELECT transaction_id, title, content, author_wallet, author_handle, published_at
        FROM posts 
        WHERE published_at < ? 
        AND author_wallet != ?
        AND published_at > datetime(?, '-30 days')
        """, (date, author, date))
        
        potential_originals = cursor.fetchall()
        
        for original in potential_originals:
            orig_id, orig_title, orig_content, orig_author, orig_handle, orig_date = original
            
            # Check for remix indicators
            remix_type = self.detect_remix_type(title, content, orig_title, orig_content)
            
            if remix_type:
                similarity = self.calculate_similarity(content, orig_content)
                
                if similarity > 0.3:  # Threshold for remix detection
                    remixes.append(RemixData(
                        original_post_id=orig_id,
                        remix_post_id=post_id,
                        remix_author=author,
                        original_author=orig_author,
                        remix_date=datetime.fromisoformat(date.replace('Z', '+00:00')),
                        remix_type=remix_type,
                        engagement_boost=0.0,  # Calculate later
                        similarity_score=similarity
                    ))
        
        return remixes
    
    def detect_remix_type(self, title: str, content: str, orig_title: str, orig_content: str) -> Optional[str]:
        """Detect the type of remix relationship"""
        title_lower = title.lower()
        content_lower = content.lower()
        orig_title_lower = orig_title.lower()
        
        # Response indicators
        response_indicators = ['response to', 'reply to', 'thoughts on', 're:', 'responding to']
        if any(indicator in title_lower for indicator in response_indicators):
            return 'response'
        
        # Quote indicators
        if orig_title_lower in content_lower or any(word in content_lower for word in orig_title_lower.split()[:3]):
            return 'quote'
        
        # Thread continuation
        thread_indicators = ['part 2', 'continued', 'follow-up', 'update on']
        if any(indicator in title_lower for indicator in thread_indicators):
            return 'thread'
        
        # Derivative work
        derivative_indicators = ['inspired by', 'based on', 'building on', 'expanding on']
        if any(indicator in content_lower for indicator in derivative_indicators):
            return 'derivative'
        
        return None
    
    def calculate_similarity(self, content1: str, content2: str) -> float:
        """Calculate content similarity score"""
        # Simple word overlap similarity
        words1 = set(content1.lower().split())
        words2 = set(content2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def save_remix_relationship(self, remix: RemixData):
        """Save remix relationship to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT OR IGNORE INTO remixes 
        (original_post_id, remix_post_id, original_author, remix_author, 
         remix_date, remix_type, engagement_boost, similarity_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            remix.original_post_id, remix.remix_post_id, remix.original_author,
            remix.remix_author, remix.remix_date, remix.remix_type,
            remix.engagement_boost, 0.0  # similarity_score placeholder
        ))
        
        conn.commit()
        conn.close()
    
    def calculate_viral_scores(self):
        """Calculate viral scores for posts based on remix activity"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get posts with remix activity
        cursor.execute("""
        SELECT 
            original_post_id,
            COUNT(*) as remix_count,
            COUNT(DISTINCT remix_author) as unique_remixers,
            MIN(remix_date) as first_remix,
            MAX(remix_date) as latest_remix
        FROM remixes
        GROUP BY original_post_id
        """)
        
        viral_posts = cursor.fetchall()
        
        for post_id, remix_count, unique_remixers, first_remix, latest_remix in viral_posts:
            # Calculate viral score
            viral_score = self.calculate_viral_score(remix_count, unique_remixers, first_remix, latest_remix)
            
            # Save to viral content table
            cursor.execute('''
            INSERT OR REPLACE INTO viral_content 
            (post_id, viral_score, remix_count, peak_date, influence_network_size)
            VALUES (?, ?, ?, ?, ?)
            ''', (post_id, viral_score, remix_count, latest_remix, unique_remixers))
        
        conn.commit()
        conn.close()
    
    def calculate_viral_score(self, remix_count: int, unique_remixers: int, 
                            first_remix: str, latest_remix: str) -> float:
        """Calculate viral score based on remix metrics"""
        # Base score from remix count
        base_score = min(remix_count * 10, 100)
        
        # Diversity bonus (unique remixers)
        diversity_bonus = min(unique_remixers * 5, 50)
        
        # Velocity bonus (how quickly it spread)
        try:
            first_date = datetime.fromisoformat(first_remix.replace('Z', '+00:00'))
            latest_date = datetime.fromisoformat(latest_remix.replace('Z', '+00:00'))
            time_span = (latest_date - first_date).total_seconds() / 3600  # hours
            
            if time_span > 0:
                velocity = remix_count / time_span
                velocity_bonus = min(velocity * 2, 30)
            else:
                velocity_bonus = 30  # Instant viral
        except:
            velocity_bonus = 0
        
        return min(base_score + diversity_bonus + velocity_bonus, 200)
    
    def build_influence_network(self) -> nx.DiGraph:
        """Build network graph of influence relationships"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT original_author, remix_author, COUNT(*) as strength
        FROM remixes
        GROUP BY original_author, remix_author
        """)
        
        relationships = cursor.fetchall()
        conn.close()
        
        # Build directed graph
        G = nx.DiGraph()
        
        for original, remixer, strength in relationships:
            G.add_edge(original, remixer, weight=strength)
        
        return G
    
    def get_top_influencers(self, limit: int = 20) -> List[Dict]:
        """Get top influencers based on remix network"""
        G = self.build_influence_network()
        
        if not G.nodes():
            return []
        
        # Calculate influence metrics
        in_degree = dict(G.in_degree(weight='weight'))  # How much others remix them
        out_degree = dict(G.out_degree(weight='weight'))  # How much they remix others
        pagerank = nx.pagerank(G, weight='weight')
        
        # Combine metrics
        influencers = []
        for node in G.nodes():
            influence_score = (
                in_degree.get(node, 0) * 2 +  # Being remixed is more valuable
                pagerank.get(node, 0) * 100 +
                out_degree.get(node, 0) * 0.5  # Small bonus for being active
            )
            
            influencers.append({
                'author': node,
                'influence_score': influence_score,
                'times_remixed': in_degree.get(node, 0),
                'times_remixing': out_degree.get(node, 0),
                'pagerank': pagerank.get(node, 0)
            })
        
        return sorted(influencers, key=lambda x: x['influence_score'], reverse=True)[:limit]
    
    def get_remix_analytics(self) -> Dict:
        """Get comprehensive remix analytics"""
        conn = sqlite3.connect(self.db_path)
        
        # Basic stats
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM remixes")
        total_remixes = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT original_post_id) FROM remixes")
        posts_remixed = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT remix_author) FROM remixes")
        active_remixers = cursor.fetchone()[0]
        
        # Remix types
        cursor.execute("""
        SELECT remix_type, COUNT(*) 
        FROM remixes 
        GROUP BY remix_type 
        ORDER BY COUNT(*) DESC
        """)
        remix_types = dict(cursor.fetchall())
        
        # Top viral posts
        cursor.execute("""
        SELECT p.title, p.author_handle, v.viral_score, v.remix_count
        FROM viral_content v
        JOIN posts p ON v.post_id = p.transaction_id
        ORDER BY v.viral_score DESC
        LIMIT 10
        """)
        viral_posts = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_remixes': total_remixes,
            'posts_remixed': posts_remixed,
            'active_remixers': active_remixers,
            'remix_types': remix_types,
            'viral_posts': [
                {
                    'title': title,
                    'author': author,
                    'viral_score': score,
                    'remix_count': count
                }
                for title, author, score, count in viral_posts
            ],
            'top_influencers': self.get_top_influencers(10)
        }

def main():
    """Run remix analysis"""
    tracker = RemixTracker()
    
    print("🔄 Paragraph Remix Tracker")
    print("=" * 40)
    
    # Detect remixes
    tracker.detect_remixes(lookback_days=60)
    
    # Calculate viral scores
    tracker.calculate_viral_scores()
    
    # Get analytics
    analytics = tracker.get_remix_analytics()
    
    print(f"\n📊 Remix Analytics:")
    print(f"  Total Remixes: {analytics['total_remixes']}")
    print(f"  Posts Remixed: {analytics['posts_remixed']}")
    print(f"  Active Remixers: {analytics['active_remixers']}")
    
    print(f"\n🔥 Top Viral Posts:")
    for i, post in enumerate(analytics['viral_posts'][:5], 1):
        print(f"  {i}. {post['title'][:50]}...")
        print(f"     By: {post['author']} | Score: {post['viral_score']:.1f} | Remixes: {post['remix_count']}")
    
    print(f"\n👑 Top Influencers:")
    for i, influencer in enumerate(analytics['top_influencers'][:5], 1):
        print(f"  {i}. {influencer['author']}")
        print(f"     Influence Score: {influencer['influence_score']:.1f}")
        print(f"     Times Remixed: {influencer['times_remixed']}")

if __name__ == "__main__":
    main()
