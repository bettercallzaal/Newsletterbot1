#!/usr/bin/env python3
"""
Enhanced Data Collector for Paragraph CRM
Scales data collection with advanced filtering, batch processing, and real-time monitoring
"""

import sqlite3
import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set
from dataclasses import dataclass
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
import threading

@dataclass
class CollectionStats:
    """Statistics for data collection session"""
    total_transactions: int = 0
    processed_posts: int = 0
    new_creators: int = 0
    failed_fetches: int = 0
    start_time: datetime = None
    end_time: datetime = None

class EnhancedDataCollector:
    """Enhanced data collection system for scaling Paragraph CRM"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.arweave_graphql = "https://arweave.net/graphql"
        self.arweave_gateway = "https://arweave.net"
        self.session = requests.Session()
        
        # Collection settings
        self.batch_size = 50
        self.max_concurrent = 10
        self.retry_attempts = 3
        self.rate_limit_delay = 0.5
        
        # Tracking
        self.processed_transactions: Set[str] = set()
        self.creator_cache: Dict[str, Dict] = {}
        self.stats = CollectionStats()
        
        # Load existing data to avoid duplicates
        self.load_existing_data()
    
    def load_existing_data(self):
        """Load existing transaction IDs to avoid duplicates"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT transaction_id FROM posts")
            existing_ids = cursor.fetchall()
            
            self.processed_transactions = {row[0] for row in existing_ids}
            print(f"📚 Loaded {len(self.processed_transactions)} existing posts")
            
            conn.close()
        except Exception as e:
            print(f"⚠️ Error loading existing data: {e}")
    
    def fetch_transactions_batch(self, cursor: str = None, limit: int = 100) -> Dict:
        """Fetch a batch of transactions from Arweave"""
        
        query = """
        query GetParagraphPosts($cursor: String, $limit: Int!) {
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
                        block { 
                            timestamp 
                            height 
                        }
                        owner { address }
                    }
                }
            }
        }
        """
        
        variables = {"limit": limit}
        if cursor:
            variables["cursor"] = cursor
        
        try:
            response = self.session.post(
                self.arweave_graphql,
                json={"query": query, "variables": variables},
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            if 'errors' in data:
                print(f"❌ GraphQL errors: {data['errors']}")
                return {}
            
            return data.get('data', {}).get('transactions', {})
            
        except Exception as e:
            print(f"❌ Error fetching batch: {e}")
            return {}
    
    def fetch_post_content_with_retry(self, transaction_id: str) -> Optional[Dict]:
        """Fetch post content with retry logic"""
        
        for attempt in range(self.retry_attempts):
            try:
                response = self.session.get(
                    f"{self.arweave_gateway}/{transaction_id}",
                    timeout=20
                )
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 404:
                    return None  # Post doesn't exist
                else:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    
            except Exception as e:
                if attempt == self.retry_attempts - 1:
                    print(f"❌ Failed to fetch {transaction_id}: {e}")
                    self.stats.failed_fetches += 1
                else:
                    time.sleep(2 ** attempt)
        
        return None
    
    def process_transaction_enhanced(self, transaction_node: Dict) -> Optional[Dict]:
        """Enhanced transaction processing with better content extraction"""
        
        transaction_id = transaction_node['id']
        
        # Skip if already processed
        if transaction_id in self.processed_transactions:
            return None
        
        # Parse tags
        tags = {tag['name']: tag['value'] for tag in transaction_node.get('tags', [])}
        
        # Enhanced filtering
        if not self.is_valid_paragraph_post(tags):
            return None
        
        # Get post content
        post_data = self.fetch_post_content_with_retry(transaction_id)
        if not post_data:
            return None
        
        # Enhanced content extraction
        processed_post = self.extract_enhanced_post_data(
            transaction_id, transaction_node, tags, post_data
        )
        
        if processed_post:
            self.processed_transactions.add(transaction_id)
            self.stats.processed_posts += 1
            
            # Cache creator info
            creator_wallet = tags.get('Contributor', '')
            if creator_wallet and creator_wallet not in self.creator_cache:
                self.creator_cache[creator_wallet] = self.extract_creator_info(tags, post_data)
                self.stats.new_creators += 1
        
        return processed_post
    
    def is_valid_paragraph_post(self, tags: Dict) -> bool:
        """Enhanced validation for Paragraph posts"""
        
        # Must have AppName: Paragraph
        if tags.get('AppName') != 'Paragraph':
            return False
        
        # Must have basic required fields
        required_fields = ['Contributor', 'PostId']
        if not all(field in tags for field in required_fields):
            return False
        
        # Filter out test/spam posts
        title = tags.get('Title', '').lower()
        if any(spam_word in title for spam_word in ['test', 'spam', 'delete']):
            return False
        
        return True
    
    def extract_enhanced_post_data(self, transaction_id: str, node: Dict, 
                                 tags: Dict, post_data: Dict) -> Optional[Dict]:
        """Enhanced post data extraction with better content parsing"""
        
        # Basic info
        title = post_data.get('title', tags.get('Title', 'Untitled'))
        if not title or title == 'Untitled':
            return None
        
        # Enhanced content extraction
        content = self.extract_content_advanced(post_data)
        if not content or len(content.strip()) < 20:
            return None
        
        # Create excerpt
        excerpt = self.create_smart_excerpt(content, title)
        
        # Enhanced metadata extraction
        metadata = self.extract_enhanced_metadata(tags, post_data, node)
        
        # Content analysis
        analysis = self.analyze_content_quality(content, title)
        
        return {
            'transaction_id': transaction_id,
            'title': title,
            'content': content,
            'excerpt': excerpt,
            'metadata': metadata,
            'analysis': analysis,
            'timestamp': datetime.now().isoformat()
        }
    
    def extract_content_advanced(self, post_data: Dict) -> str:
        """Advanced content extraction from various formats"""
        
        content = ""
        
        # Try different content fields
        content_fields = ['content', 'body', 'text', 'description']
        
        for field in content_fields:
            if field in post_data:
                field_content = post_data[field]
                
                if isinstance(field_content, str):
                    content = field_content
                    break
                elif isinstance(field_content, dict):
                    # Handle TipTap JSON or other structured content
                    content = self.extract_from_structured_content(field_content)
                    if content:
                        break
        
        # Clean and normalize content
        content = self.clean_content(content)
        
        return content
    
    def extract_from_structured_content(self, structured_data: Dict) -> str:
        """Extract text from structured content (TipTap, etc.)"""
        
        def extract_text_recursive(obj):
            text_parts = []
            
            if isinstance(obj, dict):
                # Handle text nodes
                if 'text' in obj:
                    text_parts.append(obj['text'])
                
                # Handle content arrays
                if 'content' in obj and isinstance(obj['content'], list):
                    for item in obj['content']:
                        text_parts.append(extract_text_recursive(item))
                
                # Handle other nested structures
                for key, value in obj.items():
                    if key not in ['text', 'content'] and isinstance(value, (dict, list)):
                        text_parts.append(extract_text_recursive(value))
            
            elif isinstance(obj, list):
                for item in obj:
                    text_parts.append(extract_text_recursive(item))
            
            return ' '.join(filter(None, text_parts))
        
        return extract_text_recursive(structured_data)
    
    def clean_content(self, content: str) -> str:
        """Clean and normalize content"""
        
        if not content:
            return ""
        
        # Remove HTML tags
        import re
        content = re.sub(r'<[^>]+>', ' ', content)
        
        # Normalize whitespace
        content = re.sub(r'\s+', ' ', content)
        
        # Remove special characters that might cause issues
        content = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', ' ', content)
        
        return content.strip()
    
    def create_smart_excerpt(self, content: str, title: str) -> str:
        """Create intelligent excerpt from content"""
        
        # Try to find the first complete sentence
        sentences = content.split('. ')
        
        excerpt = ""
        char_count = 0
        target_length = 200
        
        for sentence in sentences:
            if char_count + len(sentence) <= target_length:
                excerpt += sentence + ". "
                char_count += len(sentence) + 2
            else:
                break
        
        # If no complete sentences fit, truncate
        if not excerpt:
            excerpt = content[:target_length] + "..."
        
        return excerpt.strip()
    
    def extract_enhanced_metadata(self, tags: Dict, post_data: Dict, node: Dict) -> Dict:
        """Extract enhanced metadata from post"""
        
        metadata = {
            'author_wallet': tags.get('Contributor', ''),
            'author_handle': tags.get('Author', ''),
            'publication_slug': tags.get('PublicationSlug', ''),
            'publication_id': tags.get('PublicationId', ''),
            'post_slug': tags.get('PostSlug', ''),
            'category': tags.get('Category', 'uncategorized'),
            'tags_raw': tags.get('Tags', ''),
            'block_height': node.get('block', {}).get('height', 0),
            'block_timestamp': node.get('block', {}).get('timestamp', 0),
            'owner_address': node.get('owner', {}).get('address', '')
        }
        
        # Parse tags
        if metadata['tags_raw']:
            metadata['tags_list'] = [tag.strip() for tag in metadata['tags_raw'].split(',')]
        else:
            metadata['tags_list'] = []
        
        # Extract additional metadata from post data
        if 'publishedAt' in post_data:
            metadata['published_at'] = post_data['publishedAt']
        elif metadata['block_timestamp']:
            metadata['published_at'] = datetime.fromtimestamp(metadata['block_timestamp']).isoformat()
        else:
            metadata['published_at'] = datetime.now().isoformat()
        
        return metadata
    
    def analyze_content_quality(self, content: str, title: str) -> Dict:
        """Analyze content quality metrics"""
        
        words = content.split()
        sentences = content.split('.')
        
        analysis = {
            'word_count': len(words),
            'sentence_count': len(sentences),
            'avg_sentence_length': len(words) / max(len(sentences), 1),
            'reading_time_minutes': max(1, len(words) // 200),
            'title_length': len(title.split()),
            'content_depth_score': min(100, (len(words) / 10) + (len(sentences) * 2))
        }
        
        # Quality indicators
        analysis['has_questions'] = '?' in content
        analysis['has_lists'] = any(indicator in content.lower() for indicator in ['1.', '2.', '•', '-'])
        analysis['has_links'] = 'http' in content.lower()
        analysis['technical_content'] = any(term in content.lower() for term in [
            'api', 'blockchain', 'smart contract', 'token', 'protocol'
        ])
        
        return analysis
    
    def extract_creator_info(self, tags: Dict, post_data: Dict) -> Dict:
        """Extract creator information"""
        
        return {
            'wallet': tags.get('Contributor', ''),
            'handle': tags.get('Author', ''),
            'first_seen': datetime.now().isoformat(),
            'publication_slug': tags.get('PublicationSlug', ''),
            'estimated_follower_count': 0,  # To be updated later
            'content_categories': [tags.get('Category', 'uncategorized')],
            'posting_frequency': 'unknown'
        }
    
    def save_enhanced_post(self, post_data: Dict):
        """Save enhanced post data to database"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Prepare data
        metadata = post_data['metadata']
        analysis = post_data['analysis']
        
        try:
            cursor.execute('''
            INSERT OR REPLACE INTO posts (
                transaction_id, title, content, excerpt, 
                author_wallet, author_handle, publication_slug,
                category, tags, published_at, word_count, 
                reading_time_minutes, has_paywall, tip_enabled,
                token_gated, nft_gated, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                post_data['transaction_id'],
                post_data['title'],
                post_data['content'],
                post_data['excerpt'],
                metadata['author_wallet'],
                metadata['author_handle'],
                metadata['publication_slug'],
                metadata['category'],
                json.dumps(metadata['tags_list']),
                metadata['published_at'],
                analysis['word_count'],
                analysis['reading_time_minutes'],
                False,  # has_paywall - to be detected
                True,   # tip_enabled - assume true
                False,  # token_gated - to be detected
                False,  # nft_gated - to be detected
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            
            conn.commit()
            
        except Exception as e:
            print(f"❌ Error saving post {post_data['transaction_id']}: {e}")
        finally:
            conn.close()
    
    def run_enhanced_collection(self, max_posts: int = 1000, hours_back: int = 168) -> CollectionStats:
        """Run enhanced data collection with improved efficiency"""
        
        print(f"🚀 Starting Enhanced Data Collection")
        print(f"📊 Target: {max_posts} posts from last {hours_back} hours")
        print("=" * 60)
        
        self.stats = CollectionStats()
        self.stats.start_time = datetime.now()
        
        cursor = None
        posts_collected = 0
        
        while posts_collected < max_posts:
            # Fetch batch
            batch_data = self.fetch_transactions_batch(cursor, self.batch_size)
            
            if not batch_data or 'edges' not in batch_data:
                print("❌ No more data available")
                break
            
            edges = batch_data['edges']
            self.stats.total_transactions += len(edges)
            
            # Process batch
            batch_posts = []
            for edge in edges:
                node = edge['node']
                
                # Check timestamp filter
                timestamp = node.get('block', {}).get('timestamp', 0)
                if timestamp:
                    post_time = datetime.fromtimestamp(timestamp)
                    cutoff_time = datetime.now() - timedelta(hours=hours_back)
                    
                    if post_time < cutoff_time:
                        continue
                
                # Process transaction
                processed_post = self.process_transaction_enhanced(node)
                if processed_post:
                    batch_posts.append(processed_post)
                    posts_collected += 1
                    
                    if posts_collected % 10 == 0:
                        print(f"📊 Processed {posts_collected} posts...")
                
                # Rate limiting
                time.sleep(self.rate_limit_delay)
                
                if posts_collected >= max_posts:
                    break
            
            # Save batch
            for post in batch_posts:
                self.save_enhanced_post(post)
            
            print(f"✅ Batch complete: {len(batch_posts)} posts saved")
            
            # Check for next page
            page_info = batch_data.get('pageInfo', {})
            if not page_info.get('hasNextPage'):
                print("📄 Reached end of available data")
                break
            
            cursor = page_info.get('endCursor')
            
            # Brief pause between batches
            time.sleep(2)
        
        self.stats.end_time = datetime.now()
        
        # Print final stats
        self.print_collection_stats()
        
        return self.stats
    
    def print_collection_stats(self):
        """Print collection statistics"""
        
        duration = (self.stats.end_time - self.stats.start_time).total_seconds()
        
        print(f"\n📊 COLLECTION COMPLETE")
        print("=" * 40)
        print(f"⏱️  Duration: {duration:.1f} seconds")
        print(f"📄 Transactions Examined: {self.stats.total_transactions}")
        print(f"✅ Posts Processed: {self.stats.processed_posts}")
        print(f"👥 New Creators: {self.stats.new_creators}")
        print(f"❌ Failed Fetches: {self.stats.failed_fetches}")
        print(f"🚀 Processing Rate: {self.stats.processed_posts / (duration / 60):.1f} posts/minute")

def main():
    """Run enhanced data collection"""
    collector = EnhancedDataCollector()
    
    # Run collection
    stats = collector.run_enhanced_collection(max_posts=100, hours_back=168)  # Last week
    
    print(f"\n🎉 Enhanced data collection complete!")
    print(f"📊 Check your CRM database for new posts")

if __name__ == "__main__":
    main()
