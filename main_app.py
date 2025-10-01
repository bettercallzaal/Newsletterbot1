#!/usr/bin/env python3
"""
Paragraph Content Discovery and Response System
Main application that combines content discovery with response generation
"""

import os
import sys
import json
import argparse
from typing import List, Dict, Optional
from datetime import datetime

from paragraph_content_finder import ParagraphContentFinder, ContentItem
from style_analyzer import WritingStyleAnalyzer, StyleProfile
from enhanced_response_generator import EnhancedResponseGenerator

class ParagraphResponseSystem:
    """Main system that orchestrates content discovery and response generation"""
    
    def __init__(self, style_profile_path: Optional[str] = None):
        self.content_finder = ParagraphContentFinder()
        self.style_analyzer = WritingStyleAnalyzer()
        self.response_generator = EnhancedResponseGenerator(style_profile_path)
        self.style_profile_path = style_profile_path
        
    def setup_style_profile(self, sample_texts: List[str], save_path: str = "thezao_style_profile.json"):
        """Create and save a style profile from sample texts"""
        print("🔍 Analyzing your writing style...")
        
        profile = self.style_analyzer.create_style_profile(sample_texts)
        self.style_analyzer.save_style_profile(profile, save_path)
        
        print(f"✅ Style profile created and saved to {save_path}")
        print(f"📊 Profile summary:")
        print(f"   • Average sentence length: {profile.avg_sentence_length:.1f} words")
        print(f"   • Vocabulary complexity: {profile.vocabulary_complexity:.2f}")
        print(f"   • Writing voice: {profile.writing_voice}")
        print(f"   • Preferred topics: {', '.join(profile.preferred_topics)}")
        
        return profile
    
    def discover_content(self, query: str = "", categories: List[str] = None, limit: int = 10, 
                        hours_back: int = 24, use_real_data: bool = True) -> List[ContentItem]:
        """Discover relevant content on Paragraph"""
        if categories is None:
            categories = ['tech', 'music', 'art']
        
        print(f"🔍 Searching for {'/'.join(categories)} content from last {hours_back} hours...")
        
        # Search for content with real-time data
        content_items = self.content_finder.search_paragraph_content(
            query, limit, hours_back, use_real_data
        )
        
        # Filter by categories
        filtered_content = self.content_finder.filter_by_categories(content_items, categories)
        
        return filtered_content
    
    def generate_response_to_content(self, content_item: ContentItem, save_to_file: bool = True) -> str:
        """Generate a response to a specific content item"""
        print(f"✍️ Generating response to: {content_item.title}")
        
        # Convert ContentItem to dict for the response generator
        content_dict = {
            'title': content_item.title,
            'author': content_item.author,
            'url': content_item.url,
            'excerpt': content_item.excerpt,
            'tags': content_item.tags,
            'category': content_item.category
        }
        
        response = self.response_generator.generate_full_response(content_dict)
        
        if save_to_file:
            # Create filename from title
            safe_title = "".join(c for c in content_item.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_').lower()[:50]  # Limit length
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"response_{safe_title}_{timestamp}.md"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response)
            
            print(f"💾 Response saved to: {filename}")
        
        return response
    
    def interactive_mode(self):
        """Run the system in interactive mode"""
        print("🚀 Paragraph Response System - Interactive Mode")
        print("=" * 60)
        
        while True:
            print("\nOptions:")
            print("1. 🔍 Discover content")
            print("2. ✍️ Generate response")
            print("3. 📊 Setup style profile")
            print("4. 🔄 Batch process content")
            print("5. ❌ Exit")
            
            choice = input("\nSelect an option (1-5): ").strip()
            
            if choice == '1':
                self._interactive_discover_content()
            elif choice == '2':
                self._interactive_generate_response()
            elif choice == '3':
                self._interactive_setup_style()
            elif choice == '4':
                self._interactive_batch_process()
            elif choice == '5':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid option. Please try again.")
    
    def _interactive_discover_content(self):
        """Interactive content discovery"""
        query = input("Enter search query (or press Enter for recent content): ").strip()
        
        print("Select categories (comma-separated):")
        print("Available: tech, music, art")
        categories_input = input("Categories [tech,music,art]: ").strip()
        
        if categories_input:
            categories = [cat.strip() for cat in categories_input.split(',')]
        else:
            categories = ['tech', 'music', 'art']
        
        limit = input("Number of results [10]: ").strip()
        limit = int(limit) if limit.isdigit() else 10
        
        content_items = self.discover_content(query, categories, limit)
        self.content_finder.display_content(content_items)
        
        # Store for potential response generation
        self._last_content_items = content_items
    
    def _interactive_generate_response(self):
        """Interactive response generation"""
        if not hasattr(self, '_last_content_items') or not self._last_content_items:
            print("❌ No content available. Please discover content first.")
            return
        
        print("\nAvailable content:")
        for i, item in enumerate(self._last_content_items, 1):
            print(f"{i}. {item.title} (by @{item.author})")
        
        selection = input(f"\nSelect content to respond to (1-{len(self._last_content_items)}): ").strip()
        
        if selection.isdigit() and 1 <= int(selection) <= len(self._last_content_items):
            selected_item = self._last_content_items[int(selection) - 1]
            response = self.generate_response_to_content(selected_item)
            
            print("\n" + "="*60)
            print(response)
            print("="*60)
        else:
            print("❌ Invalid selection.")
    
    def _interactive_setup_style(self):
        """Interactive style profile setup"""
        print("\n📝 Style Profile Setup")
        print("Please provide sample texts of your writing (one per line, empty line to finish):")
        
        sample_texts = []
        while True:
            text = input().strip()
            if not text:
                break
            sample_texts.append(text)
        
        if sample_texts:
            self.setup_style_profile(sample_texts)
        else:
            print("❌ No sample texts provided.")
    
    def _interactive_batch_process(self):
        """Interactive batch processing"""
        if not hasattr(self, '_last_content_items') or not self._last_content_items:
            print("❌ No content available. Please discover content first.")
            return
        
        print(f"\n🔄 Batch processing {len(self._last_content_items)} items...")
        
        for i, item in enumerate(self._last_content_items, 1):
            print(f"\n[{i}/{len(self._last_content_items)}] Processing: {item.title}")
            self.generate_response_to_content(item, save_to_file=True)
        
        print("✅ Batch processing complete!")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Paragraph Content Discovery and Response System')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Run in interactive mode')
    parser.add_argument('--query', '-q', type=str, default='',
                       help='Search query for content')
    parser.add_argument('--categories', '-c', nargs='+',
                       choices=['tech', 'music', 'art'],
                       default=['tech', 'music', 'art'],
                       help='Categories to include')
    parser.add_argument('--limit', '-l', type=int, default=10,
                       help='Maximum number of results')
    parser.add_argument('--hours-back', '-b', type=int, default=24,
                       help='Hours back to search for content (default: 24)')
    parser.add_argument('--mock-data', '-m', action='store_true',
                       help='Use mock data instead of real Arweave data')
    parser.add_argument('--generate-all', '-g', action='store_true',
                       help='Generate responses for all found content')
    parser.add_argument('--style-profile', '-s', type=str,
                       help='Path to style profile JSON file')
    
    args = parser.parse_args()
    
    # Initialize the system
    system = ParagraphResponseSystem(args.style_profile)
    
    if args.interactive:
        system.interactive_mode()
    else:
        # Command line mode
        print("🚀 Paragraph Response System")
        print("=" * 50)
        
        # Discover content
        content_items = system.discover_content(
            args.query, 
            args.categories, 
            args.limit, 
            args.hours_back, 
            not args.mock_data  # use_real_data is opposite of mock_data
        )
        system.content_finder.display_content(content_items)
        
        # Generate responses if requested
        if args.generate_all and content_items:
            print(f"\n✍️ Generating responses for {len(content_items)} items...")
            for item in content_items:
                system.generate_response_to_content(item)
            print("✅ All responses generated!")

if __name__ == "__main__":
    main()
