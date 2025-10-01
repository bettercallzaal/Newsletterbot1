#!/usr/bin/env python3
"""
CRM Dashboard for Paragraph Analytics
Web dashboard to visualize creator and token analytics
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List
import matplotlib.pyplot as plt
import pandas as pd
from paragraph_crm import ParagraphCRM
from token_analyzer import TokenAnalyzer

class CRMDashboard:
    """Dashboard for Paragraph CRM analytics"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.crm = ParagraphCRM(db_path)
        self.token_analyzer = TokenAnalyzer(db_path)
    
    def generate_creator_report(self, creator_wallet: str) -> Dict:
        """Generate comprehensive creator report"""
        conn = sqlite3.connect(self.db_path)
        
        # Basic creator stats
        creator_stats = pd.read_sql_query("""
        SELECT 
            COUNT(*) as total_posts,
            AVG(word_count) as avg_word_count,
            AVG(reading_time_minutes) as avg_reading_time,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts,
            MIN(published_at) as first_post,
            MAX(published_at) as latest_post
        FROM posts 
        WHERE author_wallet = ?
        """, conn, params=[creator_wallet])
        
        # Posts by category
        category_stats = pd.read_sql_query("""
        SELECT category, COUNT(*) as count
        FROM posts 
        WHERE author_wallet = ?
        GROUP BY category
        ORDER BY count DESC
        """, conn, params=[creator_wallet])
        
        # Publishing frequency
        frequency_stats = pd.read_sql_query("""
        SELECT 
            DATE(published_at) as date,
            COUNT(*) as posts_count
        FROM posts 
        WHERE author_wallet = ?
        GROUP BY DATE(published_at)
        ORDER BY date
        """, conn, params=[creator_wallet])
        
        conn.close()
        
        # Token analysis
        token_portfolio = self.token_analyzer.analyze_creator_portfolio(creator_wallet)
        
        return {
            'creator_wallet': creator_wallet,
            'basic_stats': creator_stats.to_dict('records')[0] if not creator_stats.empty else {},
            'category_breakdown': category_stats.to_dict('records'),
            'publishing_frequency': frequency_stats.to_dict('records'),
            'token_portfolio': token_portfolio,
            'monetization_score': self.calculate_monetization_score(creator_wallet)
        }
    
    def calculate_monetization_score(self, creator_wallet: str) -> float:
        """Calculate monetization score for creator"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tips,
            SUM(CASE WHEN token_gated = 1 THEN 1 ELSE 0 END) as token_gated,
            SUM(CASE WHEN nft_gated = 1 THEN 1 ELSE 0 END) as nft_gated
        FROM posts 
        WHERE author_wallet = ?
        """, (creator_wallet,))
        
        stats = cursor.fetchone()
        conn.close()
        
        if stats[0] == 0:  # No posts
            return 0.0
        
        total, paywall, tips, token_gated, nft_gated = stats
        
        # Calculate score based on monetization features
        score = 0.0
        score += (paywall / total) * 40  # Paywalls worth 40 points
        score += (tips / total) * 20     # Tips worth 20 points  
        score += (token_gated / total) * 30  # Token gating worth 30 points
        score += (nft_gated / total) * 10    # NFT gating worth 10 points
        
        return min(score, 100.0)  # Cap at 100
    
    def get_platform_overview(self) -> Dict:
        """Get platform-wide analytics"""
        conn = sqlite3.connect(self.db_path)
        
        # Total stats
        total_stats = pd.read_sql_query("""
        SELECT 
            COUNT(*) as total_posts,
            COUNT(DISTINCT author_wallet) as unique_creators,
            COUNT(DISTINCT publication_slug) as unique_publications,
            AVG(word_count) as avg_word_count,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts
        FROM posts
        """, conn)
        
        # Growth over time
        growth_stats = pd.read_sql_query("""
        SELECT 
            DATE(published_at) as date,
            COUNT(*) as daily_posts,
            COUNT(DISTINCT author_wallet) as daily_creators
        FROM posts 
        WHERE published_at > datetime('now', '-30 days')
        GROUP BY DATE(published_at)
        ORDER BY date
        """, conn)
        
        # Top categories
        category_stats = pd.read_sql_query("""
        SELECT category, COUNT(*) as count
        FROM posts 
        GROUP BY category
        ORDER BY count DESC
        LIMIT 10
        """, conn)
        
        # Creator leaderboard
        creator_leaderboard = pd.read_sql_query("""
        SELECT 
            author_handle,
            COUNT(*) as post_count,
            AVG(word_count) as avg_words,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as monetized_posts
        FROM posts 
        WHERE author_handle != ''
        GROUP BY author_handle
        ORDER BY post_count DESC
        LIMIT 20
        """, conn)
        
        conn.close()
        
        return {
            'total_stats': total_stats.to_dict('records')[0] if not total_stats.empty else {},
            'growth_data': growth_stats.to_dict('records'),
            'top_categories': category_stats.to_dict('records'),
            'creator_leaderboard': creator_leaderboard.to_dict('records')
        }
    
    def analyze_token_ecosystem(self) -> Dict:
        """Analyze token ecosystem on Paragraph"""
        trending_tokens = self.token_analyzer.get_trending_tokens(30)
        
        conn = sqlite3.connect(self.db_path)
        
        # Token mention trends
        token_trends = pd.read_sql_query("""
        SELECT 
            DATE(published_at) as date,
            COUNT(*) as token_posts
        FROM posts 
        WHERE (content LIKE '%$%' OR content LIKE '%token%' OR content LIKE '%crypto%')
        AND published_at > datetime('now', '-30 days')
        GROUP BY DATE(published_at)
        ORDER BY date
        """, conn)
        
        # Creators by token activity
        token_creators = pd.read_sql_query("""
        SELECT 
            author_handle,
            COUNT(*) as token_posts,
            COUNT(*) * 100.0 / (
                SELECT COUNT(*) FROM posts p2 WHERE p2.author_wallet = posts.author_wallet
            ) as token_post_percentage
        FROM posts 
        WHERE (content LIKE '%$%' OR content LIKE '%token%')
        AND author_handle != ''
        GROUP BY author_handle, author_wallet
        HAVING COUNT(*) >= 3
        ORDER BY token_posts DESC
        LIMIT 15
        """, conn)
        
        conn.close()
        
        return {
            'trending_tokens': trending_tokens[:20],
            'token_trends': token_trends.to_dict('records'),
            'top_token_creators': token_creators.to_dict('records')
        }
    
    def export_creator_data(self, creator_wallet: str, format: str = 'json') -> str:
        """Export creator data in specified format"""
        report = self.generate_creator_report(creator_wallet)
        
        if format == 'json':
            filename = f"creator_report_{creator_wallet[:8]}.json"
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2, default=str)
        
        elif format == 'csv':
            filename = f"creator_report_{creator_wallet[:8]}.csv"
            
            # Convert to DataFrame and save
            basic_df = pd.DataFrame([report['basic_stats']])
            basic_df.to_csv(filename, index=False)
            
            # Append other data
            with open(filename, 'a') as f:
                f.write("\n\nCategory Breakdown:\n")
                pd.DataFrame(report['category_breakdown']).to_csv(f, index=False)
                
                f.write("\n\nToken Portfolio:\n")
                pd.DataFrame([report['token_portfolio']]).to_csv(f, index=False)
        
        return filename
    
    def generate_insights(self) -> List[str]:
        """Generate actionable insights from data"""
        insights = []
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check monetization adoption
        cursor.execute("""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall
        FROM posts
        """)
        total, paywall = cursor.fetchone()
        
        if total > 0:
            paywall_rate = (paywall / total) * 100
            if paywall_rate < 5:
                insights.append(f"📊 Only {paywall_rate:.1f}% of posts use paywalls - opportunity for creator monetization education")
        
        # Check creator concentration
        cursor.execute("""
        SELECT COUNT(DISTINCT author_wallet) as creators, COUNT(*) as posts
        FROM posts
        """)
        creators, posts = cursor.fetchone()
        
        if creators > 0:
            posts_per_creator = posts / creators
            if posts_per_creator < 3:
                insights.append(f"👥 Average {posts_per_creator:.1f} posts per creator - focus on creator retention")
        
        # Check token activity
        cursor.execute("""
        SELECT COUNT(*) FROM posts 
        WHERE content LIKE '%$%' OR content LIKE '%token%'
        """)
        token_posts = cursor.fetchone()[0]
        
        if total > 0:
            token_rate = (token_posts / total) * 100
            insights.append(f"🪙 {token_rate:.1f}% of posts mention tokens - {'strong' if token_rate > 20 else 'growing'} crypto focus")
        
        conn.close()
        return insights

def main():
    """Generate dashboard report"""
    dashboard = CRMDashboard()
    
    print("📊 Paragraph CRM Dashboard")
    print("=" * 50)
    
    # Platform overview
    overview = dashboard.get_platform_overview()
    stats = overview['total_stats']
    
    print(f"📈 Platform Stats:")
    print(f"  Total Posts: {stats.get('total_posts', 0):,}")
    print(f"  Unique Creators: {stats.get('unique_creators', 0):,}")
    print(f"  Publications: {stats.get('unique_publications', 0):,}")
    print(f"  Avg Word Count: {stats.get('avg_word_count', 0):.0f}")
    
    # Token ecosystem
    token_data = dashboard.analyze_token_ecosystem()
    
    print(f"\n🪙 Token Ecosystem:")
    print(f"  Trending Tokens: {len(token_data['trending_tokens'])}")
    
    for i, token in enumerate(token_data['trending_tokens'][:5], 1):
        print(f"  {i}. ${token['symbol']} - {token['mentions']} mentions")
    
    # Insights
    insights = dashboard.generate_insights()
    
    print(f"\n💡 Key Insights:")
    for insight in insights:
        print(f"  {insight}")
    
    print(f"\n📁 Data exported to paragraph_crm.db")

if __name__ == "__main__":
    main()
