#!/usr/bin/env python3
"""
Show All Real Posts from Paragraph
Displays all recent posts without filtering to see what's available
"""

import requests
import json
from datetime import datetime
from arweave_fetcher import ArweaveParagraphFetcher

def show_all_recent_posts(hours_back=72, limit=50):
    """Show all recent posts without category filtering"""
    
    print(f"🔍 Fetching ALL posts from Paragraph (last {hours_back} hours)")
    print("=" * 60)
    
    fetcher = ArweaveParagraphFetcher()
    
    # Query Arweave for transactions
    transactions = fetcher.query_arweave_posts(limit=limit)
    
    if not transactions:
        print("❌ No transactions found from Arweave")
        return
    
    print(f"📊 Found {len(transactions)} total transactions")
    print("\n📝 Processing posts...")
    
    posts_found = 0
    
    for i, transaction in enumerate(transactions):
        node = transaction['node']
        transaction_id = node['id']
        
        print(f"\n--- Post {i+1} ---")
        print(f"Transaction ID: {transaction_id}")
        
        # Parse tags
        tags_dict = fetcher.parse_arweave_tags(node.get('tags', []))
        print(f"Tags: {tags_dict}")
        
        # Try to get post content
        post_data = fetcher.get_post_content(transaction_id)
        
        if post_data:
            title = post_data.get('title', 'No title')
            print(f"📰 Title: {title}")
            
            # Get content preview
            content = fetcher.extract_text_content(post_data)
            if content:
                preview = content[:200] + "..." if len(content) > 200 else content
                print(f"📝 Content: {preview}")
                posts_found += 1
            else:
                print("📝 Content: [Could not extract content]")
                
            # Show author info
            author = tags_dict.get('Contributor', 'Unknown')
            publication = tags_dict.get('Publication', 'Unknown')
            print(f"👤 Author: {author}")
            print(f"📖 Publication: {publication}")
            
        else:
            print("❌ Could not fetch post content")
        
        print("-" * 40)
        
        # Stop after finding some posts to avoid overwhelming output
        if posts_found >= 10:
            print(f"\n... (showing first 10 posts with content)")
            break
    
    print(f"\n✅ Summary: Found {posts_found} posts with readable content out of {len(transactions)} transactions")

if __name__ == "__main__":
    show_all_recent_posts()
