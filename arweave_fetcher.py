#!/usr/bin/env python3
"""
Real-time Paragraph Content Fetcher using Arweave
Fetches live posts from Paragraph.xyz via Arweave GraphQL API
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
from dataclasses import dataclass, asdict
import re
from paragraph_content_finder import ContentItem

@dataclass
class ArweavePost:
    """Represents a post from Arweave"""
    transaction_id: str
    title: str
    content: str
    author_wallet: str
    author_handle: str
    publication_slug: str
    published_at: datetime
    tags: List[str]
    categories: List[str]
    url: str

class ArweaveParagraphFetcher:
    """Fetches Paragraph posts from Arweave in real-time"""
    
    def __init__(self):
        self.arweave_graphql_url = "https://arweave.net/graphql"
        self.arweave_gateway_url = "https://arweave.net"
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'ParagraphContentFetcher/1.0'
        })
        
        # Cache to avoid duplicate processing
        self.processed_transactions: Set[str] = set()
        
        # Keywords for categorization (from your existing system)
        self.tech_keywords = {
            'ai', 'artificial intelligence', 'machine learning', 'blockchain', 'crypto', 
            'web3', 'nft', 'defi', 'programming', 'coding', 'software', 'development',
            'tech', 'technology', 'startup', 'innovation', 'digital', 'computer',
            'algorithm', 'data', 'cloud', 'cybersecurity', 'automation'
        }
        
        self.music_keywords = {
            'music', 'song', 'album', 'artist', 'band', 'concert', 'performance',
            'instrument', 'guitar', 'piano', 'drums', 'vocals', 'melody', 'rhythm',
            'genre', 'hip hop', 'rock', 'jazz', 'classical', 'electronic', 'pop',
            'producer', 'studio', 'recording', 'audio', 'sound', 'beat', 'track'
        }
        
        self.art_keywords = {
            'art', 'artist', 'painting', 'sculpture', 'gallery', 'museum', 'creative',
            'design', 'visual', 'aesthetic', 'culture', 'exhibition', 'artwork',
            'photography', 'digital art', 'illustration', 'drawing', 'canvas',
            'contemporary', 'modern art', 'abstract', 'portrait', 'landscape'
        }
    
    def query_arweave_posts(self, hours_back: int = 24, limit: int = 100) -> List[Dict]:
        """Query Arweave for recent Paragraph posts"""
        
        # Calculate timestamp for filtering (Arweave uses block height, but we'll get recent posts)
        query = """
        query GetRecentParagraphPosts($limit: Int!) {
            transactions(
                tags: [
                    {
                        name: "AppName",
                        values: ["Paragraph"]
                    }
                ],
                sort: HEIGHT_DESC,
                first: $limit
            ) {
                edges {
                    node {
                        id
                        tags {
                            name
                            value
                        }
                        block {
                            timestamp
                            height
                        }
                    }
                }
            }
        }
        """
        
        variables = {"limit": limit}
        
        try:
            response = self.session.post(
                self.arweave_graphql_url,
                json={"query": query, "variables": variables},
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            if 'errors' in data:
                print(f"❌ GraphQL errors: {data['errors']}")
                return []
            
            return data.get('data', {}).get('transactions', {}).get('edges', [])
            
        except requests.RequestException as e:
            print(f"❌ Error querying Arweave: {e}")
            return []
    
    def get_post_content(self, transaction_id: str) -> Optional[Dict]:
        """Fetch the actual post content from Arweave"""
        try:
            url = f"{self.arweave_gateway_url}/{transaction_id}"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Paragraph stores posts as JSON
            return response.json()
            
        except (requests.RequestException, json.JSONDecodeError) as e:
            print(f"❌ Error fetching post content for {transaction_id}: {e}")
            return None
    
    def parse_arweave_tags(self, tags: List[Dict]) -> Dict[str, str]:
        """Parse Arweave tags into a dictionary"""
        tag_dict = {}
        for tag in tags:
            tag_dict[tag['name']] = tag['value']
        return tag_dict
    
    def extract_text_content(self, post_data: Dict) -> str:
        """Extract readable text from post data"""
        # Paragraph stores content in different formats
        content = ""
        
        # Try to get from different possible fields
        if 'content' in post_data:
            if isinstance(post_data['content'], str):
                content = post_data['content']
            elif isinstance(post_data['content'], dict):
                # TipTap JSON format
                content = self.extract_from_tiptap(post_data['content'])
        
        # Try HTML content
        if not content and 'html' in post_data:
            content = self.strip_html(post_data['html'])
        
        # Try body field
        if not content and 'body' in post_data:
            content = post_data['body']
        
        return content.strip()
    
    def extract_from_tiptap(self, tiptap_json: Dict) -> str:
        """Extract text from TipTap JSON format"""
        def extract_text_recursive(node):
            text = ""
            if isinstance(node, dict):
                if 'text' in node:
                    text += node['text']
                if 'content' in node:
                    for child in node['content']:
                        text += extract_text_recursive(child)
            elif isinstance(node, list):
                for item in node:
                    text += extract_text_recursive(item)
            return text
        
        return extract_text_recursive(tiptap_json)
    
    def strip_html(self, html_content: str) -> str:
        """Strip HTML tags and return plain text"""
        # Simple HTML stripping (you might want to use BeautifulSoup for better parsing)
        import re
        clean = re.compile('<.*?>')
        return re.sub(clean, '', html_content)
    
    def categorize_content(self, text: str, tags: List[str]) -> str:
        """Categorize content based on keywords"""
        text_lower = text.lower()
        tags_lower = [tag.lower() for tag in tags]
        combined_text = f"{text_lower} {' '.join(tags_lower)}"
        
        tech_score = sum(1 for keyword in self.tech_keywords if keyword in combined_text)
        music_score = sum(1 for keyword in self.music_keywords if keyword in combined_text)
        art_score = sum(1 for keyword in self.art_keywords if keyword in combined_text)
        
        if tech_score >= music_score and tech_score >= art_score and tech_score > 0:
            return 'tech'
        elif music_score >= art_score and music_score > 0:
            return 'music'
        elif art_score > 0:
            return 'art'
        else:
            return 'other'
    
    def create_paragraph_url(self, publication_slug: str, post_slug: str) -> str:
        """Create the Paragraph URL for a post"""
        return f"https://paragraph.com/@{publication_slug}/{post_slug}"
    
    def filter_by_time(self, posts: List[Dict], hours_back: int = 24) -> List[Dict]:
        """Filter posts by timestamp (last N hours)"""
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        filtered_posts = []
        
        for post in posts:
            block_info = post.get('node', {}).get('block', {})
            if 'timestamp' in block_info:
                # Arweave timestamps are in seconds
                post_time = datetime.fromtimestamp(block_info['timestamp'])
                if post_time >= cutoff_time:
                    filtered_posts.append(post)
        
        return filtered_posts
    
    def fetch_recent_posts(self, hours_back: int = 24, limit: int = 50, 
                          categories: List[str] = None) -> List[ContentItem]:
        """Fetch recent posts from Paragraph and convert to ContentItem format"""
        
        if categories is None:
            categories = ['tech', 'music', 'art']
        
        print(f"🔍 Fetching Paragraph posts from last {hours_back} hours...")
        
        # Query Arweave for recent transactions
        transactions = self.query_arweave_posts(limit=limit * 2)  # Get more to account for filtering
        
        if not transactions:
            print("❌ No transactions found")
            return []
        
        # Filter by time
        recent_transactions = self.filter_by_time(transactions, hours_back)
        print(f"📅 Found {len(recent_transactions)} posts in last {hours_back} hours")
        
        content_items = []
        processed_count = 0
        
        for transaction in recent_transactions:
            if processed_count >= limit:
                break
                
            node = transaction['node']
            transaction_id = node['id']
            
            # Skip if already processed
            if transaction_id in self.processed_transactions:
                continue
            
            # Parse tags
            tags_dict = self.parse_arweave_tags(node.get('tags', []))
            
            # Get post content
            post_data = self.get_post_content(transaction_id)
            if not post_data:
                continue
            
            # Extract information
            title = post_data.get('title', tags_dict.get('Title', 'Untitled'))
            content = self.extract_text_content(post_data)
            
            if not content or len(content) < 50:  # Skip very short posts
                continue
            
            # Create excerpt (first 200 chars)
            excerpt = content[:200] + "..." if len(content) > 200 else content
            
            # Get metadata
            author_handle = tags_dict.get('Contributor', 'unknown')
            publication_slug = tags_dict.get('Publication', 'unknown')
            post_slug = tags_dict.get('Slug', transaction_id[:8])
            
            # Extract tags for categorization
            post_tags = []
            if 'Tags' in tags_dict:
                post_tags = tags_dict['Tags'].split(',')
            
            # Categorize
            category = self.categorize_content(f"{title} {content}", post_tags)
            
            # Filter by requested categories
            if category not in categories:
                continue
            
            # Create URL
            url = self.create_paragraph_url(publication_slug, post_slug)
            
            # Create ContentItem
            content_item = ContentItem(
                title=title,
                author=author_handle,
                url=url,
                excerpt=excerpt,
                tags=post_tags,
                category=category,
                published_date=datetime.fromtimestamp(
                    node.get('block', {}).get('timestamp', time.time())
                ).strftime("%Y-%m-%d %H:%M:%S")
            )
            
            content_items.append(content_item)
            self.processed_transactions.add(transaction_id)
            processed_count += 1
            
            print(f"✅ Processed: {title[:50]}... ({category})")
        
        print(f"🎉 Successfully fetched {len(content_items)} relevant posts")
        return content_items
    
    def get_posts_by_author(self, author_wallet: str, limit: int = 10) -> List[ContentItem]:
        """Get posts by a specific author wallet address"""
        query = """
        query GetAuthorPosts($wallet: String!, $limit: Int!) {
            transactions(
                tags: [
                    {
                        name: "AppName",
                        values: ["Paragraph"]
                    },
                    {
                        name: "Contributor",
                        values: [$wallet]
                    }
                ],
                sort: HEIGHT_DESC,
                first: $limit
            ) {
                edges {
                    node {
                        id
                        tags {
                            name
                            value
                        }
                        block {
                            timestamp
                        }
                    }
                }
            }
        }
        """
        
        variables = {"wallet": author_wallet, "limit": limit}
        
        try:
            response = self.session.post(
                self.arweave_graphql_url,
                json={"query": query, "variables": variables},
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            transactions = data.get('data', {}).get('transactions', {}).get('edges', [])
            
            # Process transactions similar to fetch_recent_posts
            content_items = []
            for transaction in transactions:
                # Similar processing logic as above
                pass
            
            return content_items
            
        except requests.RequestException as e:
            print(f"❌ Error fetching author posts: {e}")
            return []

def main():
    """Test the Arweave fetcher"""
    fetcher = ArweaveParagraphFetcher()
    
    print("🚀 Testing Arweave Paragraph Fetcher")
    print("=" * 50)
    
    # Fetch recent posts
    posts = fetcher.fetch_recent_posts(hours_back=24, limit=10, categories=['tech', 'music', 'art'])
    
    if posts:
        print(f"\n📚 Found {len(posts)} posts:")
        for i, post in enumerate(posts, 1):
            print(f"\n{i}. [{post.category.upper()}] {post.title}")
            print(f"   👤 By: @{post.author}")
            print(f"   🔗 {post.url}")
            print(f"   📝 {post.excerpt[:100]}...")
            print(f"   📅 {post.published_date}")
    else:
        print("❌ No posts found. This might be due to:")
        print("   • Network connectivity issues")
        print("   • No recent posts matching your criteria")
        print("   • Arweave API limitations")

if __name__ == "__main__":
    main()
