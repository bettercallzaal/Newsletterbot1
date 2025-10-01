#!/usr/bin/env python3
"""
Paragraph CRM System
Comprehensive cache and analysis of Paragraph posts, tokens, and creator metrics
"""

import sqlite3
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import time

@dataclass
class ParagraphPost:
    """Enhanced post data structure for CRM"""
    transaction_id: str
    title: str
    author_wallet: str
    author_handle: str
    publication_slug: str
    content: str
    excerpt: str
    published_at: datetime
    category: str
    tags: List[str]
    
    # Token & Economic Data
    token_address: Optional[str] = None
    token_symbol: Optional[str] = None
    token_price: Optional[float] = None
    market_cap: Optional[float] = None
    holder_count: Optional[int] = None
    
    # Engagement Metrics
    view_count: Optional[int] = None
    like_count: Optional[int] = None
    comment_count: Optional[int] = None
    remix_count: Optional[int] = None
    share_count: Optional[int] = None
    
    # Support Mechanisms
    has_paywall: bool = False
    subscription_price: Optional[float] = None
    tip_enabled: bool = False
    nft_gated: bool = False
    token_gated: bool = False
    
    # Content Analysis
    word_count: int = 0
    reading_time_minutes: int = 0
    sentiment_score: Optional[float] = None
    topics: List[str] = None
    
    # Creator Metrics
    author_follower_count: Optional[int] = None
    author_post_count: Optional[int] = None
    author_total_earnings: Optional[float] = None

class ParagraphCRM:
    """Comprehensive CRM system for Paragraph ecosystem"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.init_database()
        self.arweave_url = "https://arweave.net/graphql"
        
    def init_database(self):
        """Initialize SQLite database with comprehensive schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Posts table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            transaction_id TEXT PRIMARY KEY,
            title TEXT,
            author_wallet TEXT,
            author_handle TEXT,
            publication_slug TEXT,
            content TEXT,
            excerpt TEXT,
            published_at TIMESTAMP,
            category TEXT,
            tags TEXT,
            
            -- Token data
            token_address TEXT,
            token_symbol TEXT,
            token_price REAL,
            market_cap REAL,
            holder_count INTEGER,
            
            -- Engagement
            view_count INTEGER,
            like_count INTEGER,
            comment_count INTEGER,
            remix_count INTEGER,
            share_count INTEGER,
            
            -- Monetization
            has_paywall BOOLEAN,
            subscription_price REAL,
            tip_enabled BOOLEAN,
            nft_gated BOOLEAN,
            token_gated BOOLEAN,
            
            -- Analysis
            word_count INTEGER,
            reading_time_minutes INTEGER,
            sentiment_score REAL,
            topics TEXT,
            
            -- Creator metrics
            author_follower_count INTEGER,
            author_post_count INTEGER,
            author_total_earnings REAL,
            
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Authors/Creators table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS creators (
            wallet_address TEXT PRIMARY KEY,
            handle TEXT,
            display_name TEXT,
            bio TEXT,
            follower_count INTEGER,
            following_count INTEGER,
            post_count INTEGER,
            total_earnings REAL,
            token_address TEXT,
            token_symbol TEXT,
            verified BOOLEAN,
            created_at TIMESTAMP,
            last_post_at TIMESTAMP,
            avg_engagement_rate REAL,
            top_categories TEXT
        )
        ''')
        
        # Publications table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS publications (
            slug TEXT PRIMARY KEY,
            name TEXT,
            description TEXT,
            owner_wallet TEXT,
            subscriber_count INTEGER,
            post_count INTEGER,
            revenue REAL,
            token_address TEXT,
            created_at TIMESTAMP
        )
        ''')
        
        # Token analytics table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS token_analytics (
            token_address TEXT,
            symbol TEXT,
            price REAL,
            market_cap REAL,
            volume_24h REAL,
            holder_count INTEGER,
            associated_posts INTEGER,
            timestamp TIMESTAMP,
            PRIMARY KEY (token_address, timestamp)
        )
        ''')
        
        # Engagement tracking
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS engagement_history (
            post_id TEXT,
            metric_type TEXT,
            value INTEGER,
            timestamp TIMESTAMP,
            PRIMARY KEY (post_id, metric_type, timestamp)
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def fetch_historical_posts(self, start_date: datetime, batch_size: int = 100):
        """Fetch all posts since remixing was available"""
        print(f"🔍 Fetching posts since {start_date.strftime('%Y-%m-%d')}")
        
        # Query for posts since remixing feature
        query = '''
        query GetHistoricalPosts($cursor: String, $limit: Int!) {
            transactions(
                tags: [
                    { name: "AppName", values: ["Paragraph"] }
                ],
                sort: HEIGHT_DESC,
                after: $cursor,
                first: $limit
            ) {
                pageInfo {
                    hasNextPage
                    endCursor
                }
                edges {
                    node {
                        id
                        tags { name value }
                        block { timestamp height }
                    }
                }
            }
        }
        '''
        
        cursor = None
        total_processed = 0
        
        while True:
            variables = {"limit": batch_size}
            if cursor:
                variables["cursor"] = cursor
            
            try:
                response = requests.post(
                    self.arweave_url,
                    json={"query": query, "variables": variables},
                    timeout=30
                )
                
                data = response.json()
                edges = data.get('data', {}).get('transactions', {}).get('edges', [])
                
                if not edges:
                    break
                
                for edge in edges:
                    post = self.process_post_transaction(edge['node'])
                    if post and post.published_at >= start_date:
                        self.save_post(post)
                        total_processed += 1
                        
                        if total_processed % 50 == 0:
                            print(f"📊 Processed {total_processed} posts...")
                
                # Check for next page
                page_info = data.get('data', {}).get('transactions', {}).get('pageInfo', {})
                if not page_info.get('hasNextPage'):
                    break
                
                cursor = page_info.get('endCursor')
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"❌ Error fetching batch: {e}")
                break
        
        print(f"✅ Completed: {total_processed} posts processed")
    
    def process_post_transaction(self, node: Dict) -> Optional[ParagraphPost]:
        """Process a single post transaction into structured data"""
        try:
            transaction_id = node['id']
            tags = {tag['name']: tag['value'] for tag in node.get('tags', [])}
            
            # Get post content
            post_data = self.fetch_post_content(transaction_id)
            if not post_data:
                return None
            
            # Extract basic info
            title = post_data.get('title', tags.get('Title', 'Untitled'))
            content = self.extract_content(post_data)
            
            # Create post object
            post = ParagraphPost(
                transaction_id=transaction_id,
                title=title,
                author_wallet=tags.get('Contributor', ''),
                author_handle=tags.get('Author', ''),
                publication_slug=tags.get('PublicationSlug', ''),
                content=content,
                excerpt=content[:300] + "..." if len(content) > 300 else content,
                published_at=datetime.fromtimestamp(node.get('block', {}).get('timestamp', 0)),
                category=tags.get('Category', 'uncategorized'),
                tags=tags.get('Tags', '').split(',') if tags.get('Tags') else [],
                word_count=len(content.split()),
                reading_time_minutes=max(1, len(content.split()) // 200)
            )
            
            # Enhance with additional data
            self.enhance_post_data(post)
            
            return post
            
        except Exception as e:
            print(f"❌ Error processing post {node.get('id', 'unknown')}: {e}")
            return None
    
    def fetch_post_content(self, transaction_id: str) -> Optional[Dict]:
        """Fetch post content from Arweave"""
        try:
            response = requests.get(f"https://arweave.net/{transaction_id}", timeout=30)
            return response.json()
        except:
            return None
    
    def extract_content(self, post_data: Dict) -> str:
        """Extract readable content from post data"""
        # Try different content fields
        for field in ['content', 'body', 'text']:
            if field in post_data:
                content = post_data[field]
                if isinstance(content, str):
                    return content
                elif isinstance(content, dict):
                    return self.extract_from_tiptap(content)
        return ""
    
    def extract_from_tiptap(self, tiptap_json: Dict) -> str:
        """Extract text from TipTap JSON format"""
        def extract_recursive(node):
            text = ""
            if isinstance(node, dict):
                if 'text' in node:
                    text += node['text']
                if 'content' in node:
                    for child in node['content']:
                        text += extract_recursive(child)
            return text
        return extract_recursive(tiptap_json)
    
    def enhance_post_data(self, post: ParagraphPost):
        """Enhance post with token, engagement, and creator data"""
        # Check for associated tokens
        self.fetch_token_data(post)
        
        # Get creator metrics
        self.fetch_creator_metrics(post)
        
        # Analyze monetization features
        self.analyze_monetization(post)
    
    def fetch_token_data(self, post: ParagraphPost):
        """Fetch token data associated with post/creator"""
        # This would integrate with token APIs like CoinGecko, Dexscreener
        # Placeholder for token discovery logic
        pass
    
    def fetch_creator_metrics(self, post: ParagraphPost):
        """Fetch creator follower count, earnings, etc."""
        # This would integrate with Paragraph's API when available
        # Or scrape public profile data
        pass
    
    def analyze_monetization(self, post: ParagraphPost):
        """Analyze monetization features in post"""
        content_lower = post.content.lower()
        
        # Check for paywalls, subscriptions, tips
        post.has_paywall = 'paywall' in content_lower or 'subscribe' in content_lower
        post.tip_enabled = 'tip' in content_lower or 'donate' in content_lower
        post.nft_gated = 'nft' in content_lower and ('gate' in content_lower or 'holder' in content_lower)
        post.token_gated = 'token' in content_lower and ('gate' in content_lower or 'holder' in content_lower)
    
    def save_post(self, post: ParagraphPost):
        """Save post to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT OR REPLACE INTO posts VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
        )
        ''', (
            post.transaction_id, post.title, post.author_wallet, post.author_handle,
            post.publication_slug, post.content, post.excerpt, post.published_at,
            post.category, json.dumps(post.tags),
            
            post.token_address, post.token_symbol, post.token_price, post.market_cap,
            post.holder_count, post.view_count, post.like_count, post.comment_count,
            post.remix_count, post.share_count,
            
            post.has_paywall, post.subscription_price, post.tip_enabled,
            post.nft_gated, post.token_gated, post.word_count, post.reading_time_minutes,
            post.sentiment_score, json.dumps(post.topics or []),
            
            post.author_follower_count, post.author_post_count, post.author_total_earnings
        ))
        
        conn.commit()
        conn.close()
    
    def get_analytics_dashboard(self) -> Dict:
        """Generate comprehensive analytics dashboard"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total posts
        cursor.execute("SELECT COUNT(*) FROM posts")
        total_posts = cursor.fetchone()[0]
        
        # Posts by category
        cursor.execute("SELECT category, COUNT(*) FROM posts GROUP BY category ORDER BY COUNT(*) DESC")
        posts_by_category = dict(cursor.fetchall())
        
        # Top creators
        cursor.execute("""
        SELECT author_handle, COUNT(*) as post_count, AVG(word_count) as avg_words
        FROM posts 
        WHERE author_handle != '' 
        GROUP BY author_handle 
        ORDER BY post_count DESC 
        LIMIT 10
        """)
        top_creators = cursor.fetchall()
        
        # Monetization stats
        cursor.execute("SELECT COUNT(*) FROM posts WHERE has_paywall = 1")
        paywall_posts = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM posts WHERE tip_enabled = 1")
        tip_enabled_posts = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM posts WHERE token_gated = 1")
        token_gated_posts = cursor.fetchone()[0]
        
        # Content stats
        cursor.execute("SELECT AVG(word_count), AVG(reading_time_minutes) FROM posts WHERE word_count > 0")
        avg_stats = cursor.fetchone()
        
        conn.close()
        
        return {
            'total_posts': total_posts,
            'posts_by_category': posts_by_category,
            'top_creators': top_creators,
            'monetization': {
                'paywall_posts': paywall_posts,
                'tip_enabled': tip_enabled_posts,
                'token_gated': token_gated_posts
            },
            'content_stats': {
                'avg_word_count': avg_stats[0] or 0,
                'avg_reading_time': avg_stats[1] or 0
            }
        }

def main():
    """Initialize and run CRM system"""
    crm = ParagraphCRM()
    
    print("🚀 Paragraph CRM System")
    print("=" * 50)
    
    # Set start date to when remixing became available (estimate)
    start_date = datetime(2023, 1, 1)  # Adjust based on actual remix feature launch
    
    print(f"📅 Fetching posts since {start_date.strftime('%Y-%m-%d')}")
    crm.fetch_historical_posts(start_date, batch_size=50)
    
    # Generate analytics
    analytics = crm.get_analytics_dashboard()
    
    print("\n📊 Analytics Dashboard")
    print("=" * 30)
    print(f"Total Posts: {analytics['total_posts']}")
    print(f"Average Word Count: {analytics['content_stats']['avg_word_count']:.0f}")
    print(f"Average Reading Time: {analytics['content_stats']['avg_reading_time']:.1f} minutes")
    
    print(f"\n💰 Monetization:")
    print(f"  Paywall Posts: {analytics['monetization']['paywall_posts']}")
    print(f"  Tip-Enabled: {analytics['monetization']['tip_enabled']}")
    print(f"  Token-Gated: {analytics['monetization']['token_gated']}")
    
    print(f"\n🏆 Top Categories:")
    for category, count in list(analytics['posts_by_category'].items())[:5]:
        print(f"  {category}: {count} posts")

if __name__ == "__main__":
    main()
