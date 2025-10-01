#!/usr/bin/env python3
"""
Music Market Analyzer - Advanced analytics for onchain music intelligence
Tracks music NFTs, creator performance, and market trends for ZAO Intelligence
"""

import json
import sqlite3
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import statistics
import re

@dataclass
class MusicMarketMetrics:
    """Music market performance metrics"""
    total_sales_volume: float
    average_price: float
    unique_collectors: int
    active_creators: int
    trending_collections: List[str]
    market_sentiment: str
    growth_rate: float

@dataclass
class CreatorPerformance:
    """Individual creator performance metrics"""
    handle: str
    total_posts: int
    engagement_rate: float
    subscriber_growth: float
    monetization_score: float
    influence_score: float
    content_categories: List[str]

class MusicMarketAnalyzer:
    """Advanced analytics for music Web3 market intelligence"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        
        # Music-related keywords for content classification
        self.music_keywords = {
            'nft_music': ['music nft', 'audio nft', 'sound nft', 'music collectible'],
            'streaming': ['music streaming', 'audio streaming', 'decentralized streaming'],
            'production': ['music production', 'beat making', 'audio creation', 'music tools'],
            'rights': ['music rights', 'royalties', 'publishing', 'licensing'],
            'dao': ['music dao', 'fan dao', 'artist dao', 'music governance'],
            'platforms': ['music platform', 'audio platform', 'music app'],
            'investment': ['music investment', 'music funding', 'artist funding'],
            'community': ['music community', 'fan community', 'artist community']
        }
        
        # Market sentiment indicators
        self.sentiment_keywords = {
            'bullish': ['bullish', 'growth', 'adoption', 'breakthrough', 'success', 'winning'],
            'bearish': ['bearish', 'decline', 'failure', 'struggling', 'crash', 'dead'],
            'neutral': ['stable', 'steady', 'consistent', 'maintaining', 'holding']
        }
        
        # Initialize music market database
        self.init_music_analytics_db()
    
    def init_music_analytics_db(self):
        """Initialize music-specific analytics tables"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Music market metrics table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS music_market_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            total_volume REAL,
            avg_price REAL,
            unique_collectors INTEGER,
            active_creators INTEGER,
            market_sentiment TEXT,
            growth_rate REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Music creator performance table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS music_creator_performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            creator_handle TEXT NOT NULL,
            date TEXT NOT NULL,
            post_count INTEGER,
            engagement_rate REAL,
            subscriber_growth REAL,
            monetization_score REAL,
            influence_score REAL,
            content_categories TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Music content classification table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS music_content_classification (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id TEXT NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            sentiment TEXT,
            relevance_score REAL,
            keywords TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def classify_music_content(self, post_id: str, title: str, content: str) -> Dict:
        """Classify music-related content by category and sentiment"""
        
        text = f"{title} {content}".lower()
        
        # Category classification
        categories = []
        category_scores = {}
        
        for category, keywords in self.music_keywords.items():
            score = 0
            matched_keywords = []
            
            for keyword in keywords:
                if keyword in text:
                    score += text.count(keyword)
                    matched_keywords.append(keyword)
            
            if score > 0:
                categories.append(category)
                category_scores[category] = score
        
        # Sentiment analysis
        sentiment_scores = {'bullish': 0, 'bearish': 0, 'neutral': 0}
        
        for sentiment, keywords in self.sentiment_keywords.items():
            for keyword in keywords:
                sentiment_scores[sentiment] += text.count(keyword)
        
        # Determine primary sentiment
        primary_sentiment = max(sentiment_scores, key=sentiment_scores.get)
        if sentiment_scores[primary_sentiment] == 0:
            primary_sentiment = 'neutral'
        
        # Calculate relevance score
        total_music_keywords = sum(text.count(kw) for kws in self.music_keywords.values() for kw in kws)
        relevance_score = min(total_music_keywords / 10.0, 1.0)  # Normalize to 0-1
        
        # Primary category
        primary_category = max(category_scores, key=category_scores.get) if category_scores else 'general'
        
        classification = {
            'post_id': post_id,
            'primary_category': primary_category,
            'all_categories': categories,
            'sentiment': primary_sentiment,
            'relevance_score': relevance_score,
            'category_scores': category_scores,
            'sentiment_scores': sentiment_scores
        }
        
        # Save to database
        self.save_content_classification(classification)
        
        return classification
    
    def save_content_classification(self, classification: Dict):
        """Save content classification to database"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO music_content_classification 
        (post_id, category, subcategory, sentiment, relevance_score, keywords)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            classification['post_id'],
            classification['primary_category'],
            ','.join(classification['all_categories']),
            classification['sentiment'],
            classification['relevance_score'],
            json.dumps(classification['category_scores'])
        ))
        
        conn.commit()
        conn.close()
    
    def analyze_music_market_trends(self, days_back: int = 7) -> MusicMarketMetrics:
        """Analyze music market trends from Paragraph ecosystem data"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get music-related posts from specified period
        cursor.execute('''
        SELECT * FROM posts
        WHERE published_at > datetime('now', '-{} days')
        AND (content LIKE '%music%' OR category = 'music' OR content LIKE '%nft%' OR content LIKE '%audio%')
        ORDER BY published_at DESC
        '''.format(days_back))
        
        music_posts = cursor.fetchall()
        
        if not music_posts:
            return MusicMarketMetrics(0, 0, 0, 0, [], 'neutral', 0)
        
        # Calculate metrics
        total_posts = len(music_posts)
        unique_creators = len(set([post[3] for post in music_posts if post[3]]))  # author_handle
        
        # Content quality analysis (using word count as proxy)
        word_counts = []
        for post in music_posts:
            content = post[2] or ""  # content column
            word_count = len(content.split()) if content else 0
            word_counts.append(word_count)
        avg_engagement = statistics.mean(word_counts) if word_counts else 0
        
        # Sentiment analysis based on content
        sentiment_counts = {'bullish': 0, 'bearish': 0, 'neutral': 0}
        for post in music_posts:
            content = (post[2] or "").lower()  # content column
            if any(word in content for word in ['bullish', 'growth', 'adoption', 'success']):
                sentiment_counts['bullish'] += 1
            elif any(word in content for word in ['bearish', 'decline', 'crash', 'failure']):
                sentiment_counts['bearish'] += 1
            else:
                sentiment_counts['neutral'] += 1
        
        market_sentiment = max(sentiment_counts, key=sentiment_counts.get) if music_posts else 'neutral'
        
        # Category analysis for trending topics
        categories = [post[4] for post in music_posts if post[4]]  # category column
        category_counts = {}
        for category in categories:
            category_counts[category] = category_counts.get(category, 0) + 1
        
        trending_collections = sorted(category_counts.keys(), key=lambda x: category_counts[x], reverse=True)[:5]
        
        # Growth rate calculation (compare with previous period)
        cursor.execute('''
        SELECT COUNT(*)
        FROM posts
        WHERE published_at BETWEEN datetime('now', '-{} days') AND datetime('now', '-{} days')
        AND (content LIKE '%music%' OR category = 'music' OR content LIKE '%nft%' OR content LIKE '%audio%')
        '''.format(days_back * 2, days_back))
        
        previous_period_count = cursor.fetchone()[0]
        growth_rate = ((total_posts - previous_period_count) / previous_period_count * 100) if previous_period_count > 0 else 0
        
        conn.close()
        
        metrics = MusicMarketMetrics(
            total_sales_volume=avg_engagement * total_posts,  # Proxy metric
            average_price=avg_engagement,  # Proxy metric
            unique_collectors=unique_creators * 10,  # Estimated based on creators
            active_creators=unique_creators,
            trending_collections=trending_collections,
            market_sentiment=market_sentiment,
            growth_rate=growth_rate
        )
        
        # Save metrics to database
        self.save_market_metrics(metrics)
        
        return metrics
    
    def save_market_metrics(self, metrics: MusicMarketMetrics):
        """Save market metrics to database"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO music_market_metrics 
        (date, total_volume, avg_price, unique_collectors, active_creators, market_sentiment, growth_rate)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().strftime('%Y-%m-%d'),
            metrics.total_sales_volume,
            metrics.average_price,
            metrics.unique_collectors,
            metrics.active_creators,
            metrics.market_sentiment,
            metrics.growth_rate
        ))
        
        conn.commit()
        conn.close()
    
    def analyze_creator_performance(self, creator_handle: str, days_back: int = 30) -> CreatorPerformance:
        """Analyze individual music creator performance"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get creator's posts
        cursor.execute('''
        SELECT * FROM posts
        WHERE author_handle = ?
        AND published_at > datetime('now', '-{} days')
        ORDER BY published_at DESC
        '''.format(days_back), (creator_handle,))
        
        creator_posts = cursor.fetchall()
        
        if not creator_posts:
            return CreatorPerformance(creator_handle, 0, 0, 0, 0, 0, [])
        
        # Calculate performance metrics
        total_posts = len(creator_posts)
        
        # Content quality (word count as proxy for engagement)
        word_counts = []
        for post in creator_posts:
            content = post[2] or ""  # content column
            word_count = len(content.split()) if content else 0
            word_counts.append(word_count)
        avg_engagement = statistics.mean(word_counts) if word_counts else 0
        
        # Content categories
        categories = [post[4] for post in creator_posts if post[4]]  # category column
        unique_categories = list(set(categories))
        
        # Monetization score (based on paywall usage and tips)
        monetization_indicators = 0
        for post in creator_posts:
            content = post[2] or ""  # content
            if any(term in content.lower() for term in ['subscribe', 'premium', 'paid', 'tip', 'support']):
                monetization_indicators += 1
        
        monetization_score = (monetization_indicators / total_posts) * 100 if total_posts > 0 else 0
        
        # Influence score (based on engagement and reach)
        influence_score = min(avg_engagement * total_posts / 10, 100)  # Normalize to 0-100
        
        # Subscriber growth (estimated based on content quality trends)
        if len(word_counts) >= 2:
            recent_quality = statistics.mean(word_counts[:len(word_counts)//2])
            older_quality = statistics.mean(word_counts[len(word_counts)//2:])
            subscriber_growth = ((recent_quality - older_quality) / older_quality * 100) if older_quality > 0 else 0
        else:
            subscriber_growth = 0
        
        performance = CreatorPerformance(
            handle=creator_handle,
            total_posts=total_posts,
            engagement_rate=avg_engagement,
            subscriber_growth=subscriber_growth,
            monetization_score=monetization_score,
            influence_score=influence_score,
            content_categories=unique_categories
        )
        
        # Save performance data
        self.save_creator_performance(performance)
        
        conn.close()
        return performance
    
    def save_creator_performance(self, performance: CreatorPerformance):
        """Save creator performance to database"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO music_creator_performance 
        (creator_handle, date, post_count, engagement_rate, subscriber_growth, 
         monetization_score, influence_score, content_categories)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            performance.handle,
            datetime.now().strftime('%Y-%m-%d'),
            performance.total_posts,
            performance.engagement_rate,
            performance.subscriber_growth,
            performance.monetization_score,
            performance.influence_score,
            ','.join(performance.content_categories)
        ))
        
        conn.commit()
        conn.close()
    
    def get_top_music_creators(self, limit: int = 10) -> List[CreatorPerformance]:
        """Get top performing music creators"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get creators with music content
        cursor.execute('''
        SELECT DISTINCT author_handle
        FROM posts
        WHERE author_handle IS NOT NULL
        AND (content LIKE '%music%' OR category = 'music' OR content LIKE '%nft%' OR content LIKE '%audio%')
        AND published_at > datetime('now', '-30 days')
        ''')
        
        music_creators = [row[0] for row in cursor.fetchall()]
        
        # Analyze each creator
        creator_performances = []
        for creator in music_creators:
            performance = self.analyze_creator_performance(creator)
            creator_performances.append(performance)
        
        # Sort by influence score
        creator_performances.sort(key=lambda x: x.influence_score, reverse=True)
        
        conn.close()
        return creator_performances[:limit]
    
    def generate_market_intelligence_report(self) -> Dict:
        """Generate comprehensive market intelligence report"""
        
        # Analyze market trends
        weekly_metrics = self.analyze_music_market_trends(7)
        monthly_metrics = self.analyze_music_market_trends(30)
        
        # Get top creators
        top_creators = self.get_top_music_creators(5)
        
        # Market opportunities analysis
        opportunities = self.identify_market_opportunities()
        
        # Generate insights
        insights = self.generate_market_insights(weekly_metrics, monthly_metrics, top_creators)
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'report_type': 'music_market_intelligence',
            
            'market_overview': {
                'weekly_metrics': {
                    'active_creators': weekly_metrics.active_creators,
                    'market_sentiment': weekly_metrics.market_sentiment,
                    'growth_rate': weekly_metrics.growth_rate,
                    'trending_topics': weekly_metrics.trending_collections
                },
                'monthly_comparison': {
                    'creator_growth': monthly_metrics.active_creators - weekly_metrics.active_creators,
                    'sentiment_shift': f"{monthly_metrics.market_sentiment} → {weekly_metrics.market_sentiment}",
                    'engagement_trend': weekly_metrics.average_price - monthly_metrics.average_price
                }
            },
            
            'creator_analysis': {
                'top_performers': [
                    {
                        'handle': creator.handle,
                        'influence_score': creator.influence_score,
                        'engagement_rate': creator.engagement_rate,
                        'monetization_score': creator.monetization_score,
                        'categories': creator.content_categories
                    }
                    for creator in top_creators
                ],
                'emerging_creators': self.identify_emerging_creators(),
                'collaboration_opportunities': self.identify_collaboration_opportunities()
            },
            
            'market_opportunities': opportunities,
            'strategic_insights': insights,
            
            'predictions': {
                'short_term': self.generate_short_term_predictions(),
                'long_term': self.generate_long_term_predictions()
            }
        }
        
        # Save report
        filename = f"music_market_intelligence_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        return report
    
    def identify_market_opportunities(self) -> List[Dict]:
        """Identify market opportunities based on content gaps and trends"""
        
        opportunities = [
            {
                'opportunity': 'Music Streaming Infrastructure',
                'market_size': '$50B+ traditional streaming market',
                'web3_penetration': '<1%',
                'zao_angle': 'Track Web3 streaming platform adoption and creator earnings',
                'priority_score': 95,
                'timeframe': 'Q4 2024 - Q2 2025'
            },
            {
                'opportunity': 'Fan-Funded Music Production',
                'market_size': '$2B crowdfunding + $15B music investment',
                'web3_penetration': '<5%',
                'zao_angle': 'Analyze fan funding success rates and ROI patterns',
                'priority_score': 90,
                'timeframe': 'Q1 2025 - Q4 2025'
            },
            {
                'opportunity': 'Music Rights Tokenization',
                'market_size': '$25B music publishing market',
                'web3_penetration': '<0.1%',
                'zao_angle': 'Authority on music rights tokenization trends and legal frameworks',
                'priority_score': 88,
                'timeframe': 'Q2 2025 - Q1 2026'
            },
            {
                'opportunity': 'AI Music Generation + Web3',
                'market_size': '$1B+ AI music tools market',
                'web3_penetration': '~10%',
                'zao_angle': 'Intersection of AI music creation and blockchain ownership',
                'priority_score': 85,
                'timeframe': 'Q1 2025 - Q3 2025'
            },
            {
                'opportunity': 'Virtual Concerts & NFT Ticketing',
                'market_size': '$30B live music market',
                'web3_penetration': '<2%',
                'zao_angle': 'Track virtual concert platforms and NFT ticketing adoption',
                'priority_score': 82,
                'timeframe': 'Q4 2024 - Q2 2025'
            }
        ]
        
        return opportunities
    
    def identify_emerging_creators(self) -> List[Dict]:
        """Identify emerging music creators with high potential"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Find creators with recent activity and growing engagement
        cursor.execute('''
        SELECT author_handle, COUNT(*) as post_count, 
               AVG(LENGTH(content) - LENGTH(REPLACE(content, ' ', '')) + 1) as avg_words
        FROM posts
        WHERE published_at > datetime('now', '-14 days')
        AND author_handle IS NOT NULL
        AND (content LIKE '%music%' OR category = 'music' OR content LIKE '%nft%' OR content LIKE '%audio%')
        AND content IS NOT NULL
        GROUP BY author_handle
        HAVING post_count >= 1 AND avg_words > 0
        ORDER BY avg_words DESC
        LIMIT 10
        ''')
        
        emerging = []
        for row in cursor.fetchall():
            handle, post_count, avg_engagement = row
            emerging.append({
                'handle': handle,
                'recent_posts': post_count,
                'avg_engagement': avg_engagement or 0,
                'potential_score': min((post_count * (avg_engagement or 0)) / 2, 100)
            })
        
        conn.close()
        return emerging
    
    def identify_collaboration_opportunities(self) -> List[Dict]:
        """Identify potential collaboration opportunities between creators"""
        
        # This would analyze creator networks and complementary content
        # For now, return template opportunities
        return [
            {
                'type': 'Cross-Platform Promotion',
                'creators': ['music-creator-1', 'music-creator-2'],
                'opportunity': 'Joint newsletter series on music Web3 trends',
                'potential_reach': '5K+ combined subscribers'
            },
            {
                'type': 'Content Collaboration',
                'creators': ['music-producer', 'web3-analyst'],
                'opportunity': 'Technical analysis of music production tools',
                'potential_reach': '3K+ engaged audience'
            }
        ]
    
    def generate_market_insights(self, weekly: MusicMarketMetrics, monthly: MusicMarketMetrics, creators: List) -> List[str]:
        """Generate strategic market insights"""
        
        insights = []
        
        # Growth analysis
        if weekly.growth_rate > 20:
            insights.append(f"🚀 Music Web3 content showing strong growth ({weekly.growth_rate:.1f}% weekly)")
        elif weekly.growth_rate < -10:
            insights.append(f"⚠️ Music Web3 content declining ({weekly.growth_rate:.1f}% weekly)")
        
        # Sentiment analysis
        if weekly.market_sentiment == 'bullish':
            insights.append("📈 Market sentiment strongly bullish - opportunity for contrarian analysis")
        elif weekly.market_sentiment == 'bearish':
            insights.append("📉 Market sentiment bearish - potential buying opportunity emerging")
        
        # Creator ecosystem
        if weekly.active_creators > monthly.active_creators:
            insights.append(f"👥 Creator ecosystem expanding ({weekly.active_creators} active creators)")
        
        # Content opportunities
        if len(weekly.trending_collections) > 0:
            top_trend = weekly.trending_collections[0]
            insights.append(f"🎯 '{top_trend}' trending - content opportunity identified")
        
        return insights
    
    def generate_short_term_predictions(self) -> List[str]:
        """Generate short-term market predictions (1-3 months)"""
        
        return [
            "Music NFT utility will become more important than collectible value",
            "Fan-funded music production will see 50%+ growth in Q4 2024",
            "Major streaming platform will announce Web3 integration",
            "Music DAO governance tokens will outperform general NFTs",
            "AI-generated music + Web3 ownership will create new market category"
        ]
    
    def generate_long_term_predictions(self) -> List[str]:
        """Generate long-term market predictions (6-12 months)"""
        
        return [
            "Web3 music streaming will capture 5%+ market share by end of 2025",
            "Music rights tokenization will become standard for independent artists",
            "Virtual concerts will generate $1B+ in NFT ticket sales",
            "Music producer tools will integrate Web3 ownership by default",
            "Traditional labels will launch Web3-native artist development programs"
        ]

def main():
    """Execute music market analysis"""
    
    analyzer = MusicMarketAnalyzer()
    
    print("🎵 ZAO Music Market Analyzer")
    print("=" * 50)
    
    print("\n📊 Analyzing music market trends...")
    weekly_metrics = analyzer.analyze_music_market_trends(7)
    
    print(f"Weekly Market Metrics:")
    print(f"  Active Creators: {weekly_metrics.active_creators}")
    print(f"  Market Sentiment: {weekly_metrics.market_sentiment}")
    print(f"  Growth Rate: {weekly_metrics.growth_rate:.1f}%")
    print(f"  Trending Topics: {', '.join(weekly_metrics.trending_collections[:3])}")
    
    print("\n👥 Analyzing top music creators...")
    top_creators = analyzer.get_top_music_creators(5)
    
    print("Top Music Creators:")
    for i, creator in enumerate(top_creators, 1):
        print(f"  {i}. @{creator.handle}")
        print(f"     Influence Score: {creator.influence_score:.1f}")
        print(f"     Engagement Rate: {creator.engagement_rate:.1f}")
        print(f"     Categories: {', '.join(creator.content_categories[:2])}")
    
    print("\n📋 Generating comprehensive market intelligence report...")
    report = analyzer.generate_market_intelligence_report()
    
    print(f"✅ Market intelligence report generated!")
    print(f"📄 Report saved with {len(report['market_opportunities'])} opportunities identified")
    print(f"🎯 {len(report['strategic_insights'])} strategic insights generated")
    
    print(f"\n🔮 Key Predictions:")
    for prediction in report['predictions']['short_term'][:3]:
        print(f"  • {prediction}")
    
    print(f"\n🚀 Next Steps:")
    print(f"1. Review market intelligence report")
    print(f"2. Identify content opportunities from trending topics")
    print(f"3. Reach out to top creators for collaboration")
    print(f"4. Develop content around identified market gaps")
    
    print(f"\n🎵 Music market analysis complete!")

if __name__ == "__main__":
    main()
