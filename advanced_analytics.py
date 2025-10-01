#!/usr/bin/env python3
"""
Advanced Analytics for Paragraph CRM
Provides deep insights into creator behavior, content trends, and monetization patterns
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import json
from typing import Dict, List, Tuple
import numpy as np

class AdvancedAnalytics:
    """Advanced analytics engine for Paragraph CRM"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        
    def creator_performance_analysis(self) -> Dict:
        """Analyze creator performance metrics"""
        conn = sqlite3.connect(self.db_path)
        
        # Creator engagement metrics
        creator_stats = pd.read_sql_query("""
        SELECT 
            author_handle,
            author_wallet,
            COUNT(*) as total_posts,
            AVG(word_count) as avg_word_count,
            AVG(reading_time_minutes) as avg_reading_time,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts,
            SUM(CASE WHEN token_gated = 1 THEN 1 ELSE 0 END) as token_gated_posts,
            COUNT(DISTINCT category) as categories_covered,
            MAX(published_at) as latest_post,
            MIN(published_at) as first_post
        FROM posts 
        WHERE author_handle != ''
        GROUP BY author_handle, author_wallet
        ORDER BY total_posts DESC
        """, conn)
        
        # Calculate monetization score for each creator
        creator_stats['monetization_score'] = (
            (creator_stats['paywall_posts'] / creator_stats['total_posts'] * 40) +
            (creator_stats['tip_posts'] / creator_stats['total_posts'] * 20) +
            (creator_stats['token_gated_posts'] / creator_stats['total_posts'] * 30) +
            (creator_stats['categories_covered'] * 2.5)
        ).round(2)
        
        # Calculate consistency score (posts per week)
        creator_stats['first_post'] = pd.to_datetime(creator_stats['first_post'])
        creator_stats['latest_post'] = pd.to_datetime(creator_stats['latest_post'])
        creator_stats['days_active'] = (creator_stats['latest_post'] - creator_stats['first_post']).dt.days + 1
        creator_stats['posts_per_week'] = (creator_stats['total_posts'] / creator_stats['days_active'] * 7).round(2)
        
        conn.close()
        
        return {
            'creator_stats': creator_stats.to_dict('records'),
            'top_performers': creator_stats.nlargest(5, 'monetization_score').to_dict('records'),
            'most_consistent': creator_stats.nlargest(5, 'posts_per_week').to_dict('records'),
            'summary': {
                'total_creators': len(creator_stats),
                'avg_posts_per_creator': creator_stats['total_posts'].mean(),
                'avg_monetization_score': creator_stats['monetization_score'].mean(),
                'top_monetization_score': creator_stats['monetization_score'].max()
            }
        }
    
    def content_trend_analysis(self) -> Dict:
        """Analyze content trends and patterns"""
        conn = sqlite3.connect(self.db_path)
        
        # Category trends over time
        category_trends = pd.read_sql_query("""
        SELECT 
            category,
            DATE(published_at) as date,
            COUNT(*) as posts_count,
            AVG(word_count) as avg_words
        FROM posts 
        GROUP BY category, DATE(published_at)
        ORDER BY date DESC
        """, conn)
        
        # Word count distribution
        word_stats = pd.read_sql_query("""
        SELECT 
            category,
            AVG(word_count) as avg_words,
            MIN(word_count) as min_words,
            MAX(word_count) as max_words,
            COUNT(*) as post_count
        FROM posts 
        GROUP BY category
        ORDER BY avg_words DESC
        """, conn)
        
        # Content quality indicators
        quality_metrics = pd.read_sql_query("""
        SELECT 
            author_handle,
            AVG(word_count) as avg_word_count,
            AVG(reading_time_minutes) as avg_reading_time,
            COUNT(DISTINCT category) as topic_diversity,
            SUM(CASE WHEN word_count > 500 THEN 1 ELSE 0 END) as long_form_posts,
            COUNT(*) as total_posts
        FROM posts 
        WHERE author_handle != ''
        GROUP BY author_handle
        """, conn)
        
        # Calculate quality score
        quality_metrics['quality_score'] = (
            (quality_metrics['avg_word_count'] / 100) * 0.3 +
            (quality_metrics['topic_diversity'] * 10) * 0.3 +
            (quality_metrics['long_form_posts'] / quality_metrics['total_posts'] * 100) * 0.4
        ).round(2)
        
        conn.close()
        
        return {
            'category_trends': category_trends.to_dict('records'),
            'word_statistics': word_stats.to_dict('records'),
            'quality_rankings': quality_metrics.nlargest(10, 'quality_score').to_dict('records'),
            'content_insights': {
                'most_popular_category': word_stats.loc[word_stats['post_count'].idxmax(), 'category'],
                'longest_average_posts': word_stats.loc[word_stats['avg_words'].idxmax(), 'category'],
                'total_categories': len(word_stats)
            }
        }
    
    def monetization_deep_dive(self) -> Dict:
        """Deep analysis of monetization patterns"""
        conn = sqlite3.connect(self.db_path)
        
        # Monetization by category
        monetization_by_category = pd.read_sql_query("""
        SELECT 
            category,
            COUNT(*) as total_posts,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts,
            SUM(CASE WHEN token_gated = 1 THEN 1 ELSE 0 END) as token_gated_posts,
            SUM(CASE WHEN nft_gated = 1 THEN 1 ELSE 0 END) as nft_gated_posts,
            AVG(word_count) as avg_word_count
        FROM posts 
        GROUP BY category
        ORDER BY total_posts DESC
        """, conn)
        
        # Calculate monetization rates
        monetization_by_category['paywall_rate'] = (
            monetization_by_category['paywall_posts'] / monetization_by_category['total_posts'] * 100
        ).round(2)
        
        monetization_by_category['tip_rate'] = (
            monetization_by_category['tip_posts'] / monetization_by_category['total_posts'] * 100
        ).round(2)
        
        # Creator monetization strategies
        creator_monetization = pd.read_sql_query("""
        SELECT 
            author_handle,
            COUNT(*) as total_posts,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts,
            SUM(CASE WHEN token_gated = 1 THEN 1 ELSE 0 END) as token_gated_posts,
            AVG(word_count) as avg_word_count
        FROM posts 
        WHERE author_handle != ''
        GROUP BY author_handle
        HAVING COUNT(*) >= 2
        ORDER BY total_posts DESC
        """, conn)
        
        # Monetization effectiveness
        creator_monetization['monetization_diversity'] = (
            (creator_monetization['paywall_posts'] > 0).astype(int) +
            (creator_monetization['tip_posts'] > 0).astype(int) +
            (creator_monetization['token_gated_posts'] > 0).astype(int)
        )
        
        conn.close()
        
        return {
            'category_monetization': monetization_by_category.to_dict('records'),
            'creator_strategies': creator_monetization.to_dict('records'),
            'monetization_insights': {
                'highest_paywall_category': monetization_by_category.loc[
                    monetization_by_category['paywall_rate'].idxmax(), 'category'
                ] if len(monetization_by_category) > 0 else None,
                'most_tip_friendly': monetization_by_category.loc[
                    monetization_by_category['tip_rate'].idxmax(), 'category'
                ] if len(monetization_by_category) > 0 else None,
                'avg_monetization_diversity': creator_monetization['monetization_diversity'].mean()
            }
        }
    
    def token_ecosystem_analysis(self) -> Dict:
        """Analyze token mentions and crypto ecosystem"""
        conn = sqlite3.connect(self.db_path)
        
        # Token-related content analysis
        token_content = pd.read_sql_query("""
        SELECT 
            author_handle,
            category,
            title,
            content,
            published_at,
            token_gated,
            has_paywall
        FROM posts 
        WHERE content LIKE '%token%' 
           OR content LIKE '%crypto%' 
           OR content LIKE '%bitcoin%'
           OR content LIKE '%ethereum%'
           OR content LIKE '%defi%'
           OR content LIKE '%nft%'
           OR category IN ('crypto', 'tokens', 'bitcoin')
        ORDER BY published_at DESC
        """, conn)
        
        # Token mention frequency by creator
        token_creators = pd.read_sql_query("""
        SELECT 
            author_handle,
            COUNT(*) as token_posts,
            COUNT(*) * 100.0 / (
                SELECT COUNT(*) FROM posts p2 WHERE p2.author_handle = posts.author_handle
            ) as token_post_percentage,
            SUM(CASE WHEN token_gated = 1 THEN 1 ELSE 0 END) as token_gated_posts
        FROM posts 
        WHERE (content LIKE '%token%' OR content LIKE '%crypto%' OR category IN ('crypto', 'tokens', 'bitcoin'))
        AND author_handle != ''
        GROUP BY author_handle
        ORDER BY token_posts DESC
        """, conn)
        
        # Crypto category breakdown
        crypto_categories = pd.read_sql_query("""
        SELECT 
            category,
            COUNT(*) as posts,
            AVG(word_count) as avg_words,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts
        FROM posts 
        WHERE content LIKE '%crypto%' OR content LIKE '%token%' OR category IN ('crypto', 'tokens', 'bitcoin')
        GROUP BY category
        ORDER BY posts DESC
        """, conn)
        
        conn.close()
        
        return {
            'token_content': token_content.to_dict('records'),
            'top_token_creators': token_creators.to_dict('records'),
            'crypto_categories': crypto_categories.to_dict('records'),
            'ecosystem_metrics': {
                'total_token_posts': len(token_content),
                'token_focused_creators': len(token_creators),
                'avg_token_post_percentage': token_creators['token_post_percentage'].mean() if len(token_creators) > 0 else 0
            }
        }
    
    def generate_creator_report(self, creator_handle: str) -> Dict:
        """Generate detailed report for specific creator"""
        conn = sqlite3.connect(self.db_path)
        
        # Creator overview
        creator_overview = pd.read_sql_query("""
        SELECT 
            author_handle,
            author_wallet,
            COUNT(*) as total_posts,
            AVG(word_count) as avg_word_count,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts,
            COUNT(DISTINCT category) as categories_covered,
            MIN(published_at) as first_post,
            MAX(published_at) as latest_post
        FROM posts 
        WHERE author_handle = ?
        GROUP BY author_handle, author_wallet
        """, conn, params=[creator_handle])
        
        # Creator's posts
        creator_posts = pd.read_sql_query("""
        SELECT 
            title,
            category,
            word_count,
            published_at,
            has_paywall,
            tip_enabled,
            token_gated
        FROM posts 
        WHERE author_handle = ?
        ORDER BY published_at DESC
        """, conn, params=[creator_handle])
        
        # Category distribution
        category_dist = pd.read_sql_query("""
        SELECT 
            category,
            COUNT(*) as posts,
            AVG(word_count) as avg_words
        FROM posts 
        WHERE author_handle = ?
        GROUP BY category
        ORDER BY posts DESC
        """, conn, params=[creator_handle])
        
        conn.close()
        
        if len(creator_overview) == 0:
            return {"error": f"Creator {creator_handle} not found"}
        
        overview = creator_overview.iloc[0]
        
        return {
            'creator_handle': creator_handle,
            'overview': {
                'total_posts': int(overview['total_posts']),
                'avg_word_count': round(overview['avg_word_count'], 1),
                'paywall_posts': int(overview['paywall_posts']),
                'tip_posts': int(overview['tip_posts']),
                'categories_covered': int(overview['categories_covered']),
                'first_post': overview['first_post'],
                'latest_post': overview['latest_post'],
                'wallet': overview['author_wallet']
            },
            'posts': creator_posts.to_dict('records'),
            'category_distribution': category_dist.to_dict('records'),
            'insights': {
                'monetization_rate': round(overview['paywall_posts'] / overview['total_posts'] * 100, 1),
                'avg_posts_per_category': round(overview['total_posts'] / overview['categories_covered'], 1),
                'content_focus': category_dist.iloc[0]['category'] if len(category_dist) > 0 else 'Unknown'
            }
        }
    
    def export_comprehensive_report(self) -> str:
        """Export comprehensive analytics report"""
        
        print("📊 Generating Comprehensive Analytics Report...")
        
        # Gather all analytics
        creator_analysis = self.creator_performance_analysis()
        content_analysis = self.content_trend_analysis()
        monetization_analysis = self.monetization_deep_dive()
        token_analysis = self.token_ecosystem_analysis()
        
        # Compile report
        report = {
            'generated_at': datetime.now().isoformat(),
            'report_type': 'comprehensive_paragraph_analytics',
            'creator_performance': creator_analysis,
            'content_trends': content_analysis,
            'monetization_patterns': monetization_analysis,
            'token_ecosystem': token_analysis,
            'executive_summary': {
                'total_creators': creator_analysis['summary']['total_creators'],
                'avg_monetization_score': creator_analysis['summary']['avg_monetization_score'],
                'most_popular_category': content_analysis['content_insights']['most_popular_category'],
                'token_focused_creators': token_analysis['ecosystem_metrics']['token_focused_creators'],
                'total_categories': content_analysis['content_insights']['total_categories']
            }
        }
        
        # Save report
        filename = f"paragraph_analytics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📄 Report saved: {filename}")
        return filename

def main():
    """Run advanced analytics"""
    analytics = AdvancedAnalytics()
    
    print("🚀 Advanced Paragraph Analytics")
    print("=" * 50)
    
    # Creator performance
    print("\n👑 Creator Performance Analysis")
    creator_perf = analytics.creator_performance_analysis()
    
    print(f"📊 Summary:")
    print(f"  Total Creators: {creator_perf['summary']['total_creators']}")
    print(f"  Avg Posts/Creator: {creator_perf['summary']['avg_posts_per_creator']:.1f}")
    print(f"  Avg Monetization Score: {creator_perf['summary']['avg_monetization_score']:.1f}")
    
    print(f"\n🏆 Top Performers:")
    for i, creator in enumerate(creator_perf['top_performers'][:3], 1):
        print(f"  {i}. @{creator['author_handle']} - Score: {creator['monetization_score']}")
    
    # Content trends
    print(f"\n📈 Content Analysis")
    content_analysis = analytics.content_trend_analysis()
    
    print(f"📚 Content Insights:")
    insights = content_analysis['content_insights']
    print(f"  Most Popular Category: {insights['most_popular_category']}")
    print(f"  Longest Posts Category: {insights['longest_average_posts']}")
    print(f"  Total Categories: {insights['total_categories']}")
    
    # Token ecosystem
    print(f"\n🪙 Token Ecosystem")
    token_analysis = analytics.token_ecosystem_analysis()
    
    metrics = token_analysis['ecosystem_metrics']
    print(f"  Token Posts: {metrics['total_token_posts']}")
    print(f"  Token-Focused Creators: {metrics['token_focused_creators']}")
    print(f"  Avg Token Focus: {metrics['avg_token_post_percentage']:.1f}%")
    
    # Generate comprehensive report
    print(f"\n📄 Generating Comprehensive Report...")
    report_file = analytics.export_comprehensive_report()
    
    print(f"\n✅ Advanced Analytics Complete!")
    print(f"📊 View detailed report: {report_file}")

if __name__ == "__main__":
    main()
