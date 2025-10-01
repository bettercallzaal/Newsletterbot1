#!/usr/bin/env python3
"""
Paragraph Content Discovery and Response Tool
Helps find tech, music, and art content on Paragraph and generate responses
"""

import requests
import json
import re
import time
from typing import List, Dict, Optional, Set
from dataclasses import dataclass
from datetime import datetime
import argparse
import sys

@dataclass
class ContentItem:
    """Represents a piece of content from Paragraph"""
    title: str
    author: str
    url: str
    excerpt: str
    tags: List[str]
    category: str  # tech, music, art, or other
    published_date: Optional[str] = None
    
class ParagraphContentFinder:
    """Main class for discovering and analyzing Paragraph content"""
    
    def __init__(self):
        self.base_url = "https://paragraph.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Keywords for categorizing content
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
    
    def categorize_content(self, text: str) -> str:
        """Categorize content based on keywords"""
        text_lower = text.lower()
        
        tech_score = sum(1 for keyword in self.tech_keywords if keyword in text_lower)
        music_score = sum(1 for keyword in self.music_keywords if keyword in text_lower)
        art_score = sum(1 for keyword in self.art_keywords if keyword in text_lower)
        
        if tech_score >= music_score and tech_score >= art_score and tech_score > 0:
            return 'tech'
        elif music_score >= art_score and music_score > 0:
            return 'music'
        elif art_score > 0:
            return 'art'
        else:
            return 'other'
    
    def search_paragraph_content(self, query: str = "", limit: int = 20, hours_back: int = 24, 
                               use_real_data: bool = True) -> List[ContentItem]:
        """
        Search for content on Paragraph using real Arweave data or mock data
        """
        print(f"🔍 Searching Paragraph for: {query or 'recent content'}")
        
        if use_real_data:
            try:
                from arweave_fetcher import ArweaveParagraphFetcher
                fetcher = ArweaveParagraphFetcher()
                
                # Fetch real posts from Arweave
                content_items = fetcher.fetch_recent_posts(
                    hours_back=hours_back, 
                    limit=limit,
                    categories=['tech', 'music', 'art']
                )
                
                # Filter by query if provided
                if query:
                    filtered_items = []
                    query_lower = query.lower()
                    for item in content_items:
                        searchable_text = f"{item.title} {item.excerpt} {' '.join(item.tags)}".lower()
                        if query_lower in searchable_text:
                            filtered_items.append(item)
                    content_items = filtered_items
                
                if content_items:
                    print(f"✅ Found {len(content_items)} real posts from Arweave")
                    return content_items
                else:
                    print("⚠️ No real posts found, falling back to mock data")
                    
            except Exception as e:
                print(f"⚠️ Error fetching real data: {e}")
                print("📝 Falling back to mock data")
        
        # Fallback to mock data
        print("📝 Using mock data for demonstration")
        mock_content = [
            {
                "title": "The Future of AI in Music Production",
                "author": "musictech_writer",
                "url": "https://paragraph.com/@musictech_writer/ai-music-production",
                "excerpt": "Exploring how artificial intelligence is revolutionizing the way we create and produce music...",
                "tags": ["ai", "music", "technology", "production"]
            },
            {
                "title": "NFTs and Digital Art: A New Renaissance",
                "author": "crypto_artist",
                "url": "https://paragraph.com/@crypto_artist/nft-digital-art",
                "excerpt": "The intersection of blockchain technology and digital art is creating unprecedented opportunities...",
                "tags": ["nft", "art", "blockchain", "digital"]
            },
            {
                "title": "Building Decentralized Music Platforms",
                "author": "web3_dev",
                "url": "https://paragraph.com/@web3_dev/decentralized-music",
                "excerpt": "How Web3 technologies are empowering musicians to connect directly with their audience...",
                "tags": ["web3", "music", "decentralized", "platform"]
            }
        ]
        
        content_items = []
        for item in mock_content:
            full_text = f"{item['title']} {item['excerpt']} {' '.join(item['tags'])}"
            category = self.categorize_content(full_text)
            
            content_items.append(ContentItem(
                title=item['title'],
                author=item['author'],
                url=item['url'],
                excerpt=item['excerpt'],
                tags=item['tags'],
                category=category,
                published_date=datetime.now().strftime("%Y-%m-%d")
            ))
        
        return content_items
    
    def filter_by_categories(self, content_items: List[ContentItem], 
                           categories: List[str]) -> List[ContentItem]:
        """Filter content by specified categories"""
        return [item for item in content_items if item.category in categories]
    
    def display_content(self, content_items: List[ContentItem]):
        """Display found content in a readable format"""
        if not content_items:
            print("❌ No content found matching your criteria.")
            return
        
        print(f"\n📚 Found {len(content_items)} relevant articles:\n")
        
        for i, item in enumerate(content_items, 1):
            category_emoji = {
                'tech': '💻',
                'music': '🎵', 
                'art': '🎨',
                'other': '📄'
            }
            
            print(f"{i}. {category_emoji.get(item.category, '📄')} [{item.category.upper()}] {item.title}")
            print(f"   👤 By: @{item.author}")
            print(f"   🔗 {item.url}")
            print(f"   📝 {item.excerpt}")
            print(f"   🏷️  Tags: {', '.join(item.tags)}")
            print("-" * 80)

class ResponseGenerator:
    """Generate responses in thezao's writing style"""
    
    def __init__(self):
        # Placeholder for writing style analysis
        # In a real implementation, this would analyze @thezao's existing content
        self.writing_style = {
            "tone": "thoughtful and analytical",
            "structure": "clear introduction, detailed analysis, personal insights",
            "vocabulary": "accessible but sophisticated",
            "perspective": "balanced, considering multiple viewpoints",
            "length": "medium to long-form, detailed exploration"
        }
    
    def analyze_writing_style(self, sample_texts: List[str]) -> Dict:
        """Analyze writing style from sample texts"""
        # This would use NLP to analyze:
        # - Sentence length patterns
        # - Vocabulary choices
        # - Tone and sentiment
        # - Structural patterns
        # - Common phrases/expressions
        
        print("🔍 Analyzing writing style...")
        return self.writing_style
    
    def generate_response_outline(self, content_item: ContentItem) -> Dict:
        """Generate an outline for responding to content"""
        outline = {
            "hook": f"Interesting perspective on {content_item.category}...",
            "main_points": [
                f"Analysis of the key themes in '{content_item.title}'",
                "Personal insights and experiences related to the topic",
                "Broader implications for the industry/field",
                "Questions or areas for further exploration"
            ],
            "conclusion": "Synthesis and forward-looking thoughts",
            "call_to_action": "Invitation for discussion or collaboration"
        }
        return outline
    
    def generate_response_draft(self, content_item: ContentItem) -> str:
        """Generate a draft response to the content"""
        outline = self.generate_response_outline(content_item)
        
        response = f"""# Response to: {content_item.title}

## Initial Thoughts

{outline['hook']} @{content_item.author} raises some compelling points about {content_item.category} that deserve deeper exploration.

## Key Observations

{content_item.excerpt}

This touches on several important themes:

"""
        
        for point in outline['main_points']:
            response += f"- {point}\n"
        
        response += f"""

## My Perspective

[Your personal insights and experiences would go here - drawing from your background in {content_item.category}]

## Looking Forward

{outline['conclusion']}

## Discussion

{outline['call_to_action']}

---
*What are your thoughts on this? I'd love to hear different perspectives in the comments.*
"""
        
        return response

def main():
    """Main function to run the content finder"""
    parser = argparse.ArgumentParser(description='Find and respond to Paragraph content')
    parser.add_argument('--query', '-q', type=str, default='', 
                       help='Search query for content')
    parser.add_argument('--categories', '-c', nargs='+', 
                       choices=['tech', 'music', 'art'], 
                       default=['tech', 'music', 'art'],
                       help='Categories to include')
    parser.add_argument('--limit', '-l', type=int, default=10,
                       help='Maximum number of results')
    parser.add_argument('--generate-response', '-r', type=int,
                       help='Generate response for item number (1-based)')
    
    args = parser.parse_args()
    
    # Initialize the content finder
    finder = ParagraphContentFinder()
    response_gen = ResponseGenerator()
    
    print("🚀 Paragraph Content Discovery Tool")
    print("=" * 50)
    
    # Search for content
    content_items = finder.search_paragraph_content(args.query, args.limit)
    
    # Filter by categories
    filtered_content = finder.filter_by_categories(content_items, args.categories)
    
    # Display results
    finder.display_content(filtered_content)
    
    # Generate response if requested
    if args.generate_response and 1 <= args.generate_response <= len(filtered_content):
        selected_item = filtered_content[args.generate_response - 1]
        print(f"\n✍️ Generating response for: {selected_item.title}")
        print("=" * 50)
        
        response_draft = response_gen.generate_response_draft(selected_item)
        print(response_draft)
        
        # Save to file
        filename = f"response_to_{selected_item.title.lower().replace(' ', '_')}.md"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response_draft)
        print(f"\n💾 Response saved to: {filename}")

if __name__ == "__main__":
    main()
