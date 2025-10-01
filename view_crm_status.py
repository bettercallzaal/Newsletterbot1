#!/usr/bin/env python3
"""
View CRM Status and Data
Shows current state of the Paragraph CRM database
"""

import sqlite3
import json
from datetime import datetime

def view_crm_status():
    """Display current CRM database status"""
    
    print("📊 Paragraph CRM Database Status")
    print("=" * 50)
    
    conn = sqlite3.connect("paragraph_crm.db")
    cursor = conn.cursor()
    
    # Posts overview
    cursor.execute("SELECT COUNT(*) FROM posts")
    total_posts = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT author_wallet) FROM posts")
    unique_creators = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT publication_slug) FROM posts")
    unique_publications = cursor.fetchone()[0]
    
    print(f"📈 OVERVIEW:")
    print(f"  📝 Total Posts: {total_posts}")
    print(f"  👥 Unique Creators: {unique_creators}")
    print(f"  📖 Publications: {unique_publications}")
    
    # Recent posts
    cursor.execute("""
    SELECT title, author_handle, category, published_at
    FROM posts 
    ORDER BY published_at DESC 
    LIMIT 10
    """)
    
    recent_posts = cursor.fetchall()
    
    print(f"\n📚 RECENT POSTS:")
    for i, (title, author, category, date) in enumerate(recent_posts, 1):
        print(f"  {i}. [{category.upper()}] {title[:40]}...")
        print(f"     By: @{author} | {date[:10]}")
    
    # Categories breakdown
    cursor.execute("""
    SELECT category, COUNT(*) as count
    FROM posts 
    GROUP BY category 
    ORDER BY count DESC
    """)
    
    categories = cursor.fetchall()
    
    print(f"\n🏷️ CATEGORIES:")
    for category, count in categories:
        print(f"  {category}: {count} posts")
    
    # Creator stats
    cursor.execute("""
    SELECT author_handle, COUNT(*) as posts, AVG(word_count) as avg_words
    FROM posts 
    GROUP BY author_handle 
    ORDER BY posts DESC
    """)
    
    creators = cursor.fetchall()
    
    print(f"\n👑 TOP CREATORS:")
    for author, posts, avg_words in creators[:5]:
        print(f"  @{author}: {posts} posts (avg {avg_words:.0f} words)")
    
    # Monetization stats
    cursor.execute("""
    SELECT 
        SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
        SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts,
        SUM(CASE WHEN token_gated = 1 THEN 1 ELSE 0 END) as token_gated_posts,
        SUM(CASE WHEN nft_gated = 1 THEN 1 ELSE 0 END) as nft_gated_posts
    FROM posts
    """)
    
    monetization = cursor.fetchone()
    
    print(f"\n💰 MONETIZATION:")
    print(f"  🔒 Paywall Posts: {monetization[0]}")
    print(f"  💝 Tip-Enabled: {monetization[1]}")
    print(f"  🪙 Token-Gated: {monetization[2]}")
    print(f"  🖼️ NFT-Gated: {monetization[3]}")
    
    # Token mentions
    cursor.execute("""
    SELECT COUNT(*) FROM posts 
    WHERE content LIKE '%token%' OR content LIKE '%crypto%' OR content LIKE '%bitcoin%'
    """)
    
    token_posts = cursor.fetchone()[0]
    token_percentage = (token_posts / total_posts * 100) if total_posts > 0 else 0
    
    print(f"\n🪙 TOKEN ACTIVITY:")
    print(f"  Posts mentioning tokens/crypto: {token_posts} ({token_percentage:.1f}%)")
    
    # Sample post content
    cursor.execute("""
    SELECT title, content, author_handle, category
    FROM posts 
    WHERE content IS NOT NULL 
    LIMIT 1
    """)
    
    sample = cursor.fetchone()
    if sample:
        print(f"\n📄 SAMPLE POST:")
        print(f"  Title: {sample[0]}")
        print(f"  Author: @{sample[2]}")
        print(f"  Category: {sample[3]}")
        print(f"  Content: {sample[1][:200]}...")
    
    conn.close()
    
    print(f"\n✅ CRM Database Status Complete!")
    print(f"📁 Database file: paragraph_crm.db")

def export_posts_json():
    """Export posts to JSON for easy viewing"""
    
    conn = sqlite3.connect("paragraph_crm.db")
    cursor = conn.cursor()
    
    cursor.execute("""
    SELECT transaction_id, title, author_handle, publication_slug, 
           category, published_at, word_count, has_paywall, tip_enabled
    FROM posts
    ORDER BY published_at DESC
    """)
    
    posts = cursor.fetchall()
    conn.close()
    
    posts_data = []
    for post in posts:
        posts_data.append({
            'transaction_id': post[0],
            'title': post[1],
            'author': post[2],
            'publication': post[3],
            'category': post[4],
            'published_at': post[5],
            'word_count': post[6],
            'has_paywall': bool(post[7]),
            'tip_enabled': bool(post[8])
        })
    
    filename = f"paragraph_posts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, 'w') as f:
        json.dump(posts_data, f, indent=2, default=str)
    
    print(f"📄 Posts exported to: {filename}")
    return filename

def main():
    """Main function"""
    view_crm_status()
    
    print(f"\n" + "="*50)
    export_filename = export_posts_json()
    
    print(f"\n🎯 NEXT STEPS:")
    print(f"1. View detailed data: Open {export_filename}")
    print(f"2. Run analytics: python crm_dashboard.py")
    print(f"3. Add more posts: python populate_crm_with_real_data.py")
    print(f"4. Query database: sqlite3 paragraph_crm.db")

if __name__ == "__main__":
    main()
