#!/usr/bin/env python3
"""
ZAO Newsletter Analyzer
Specialized system for analyzing and optimizing ZAO newsletter content using Paragraph data
"""

import sqlite3
import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import pandas as pd
from dataclasses import dataclass
from collections import Counter

@dataclass
class NewsletterInsight:
    """Newsletter optimization insight"""
    category: str
    insight: str
    data_source: str
    confidence: float
    action_item: str

class ZAONewsletterAnalyzer:
    """Analyze Paragraph data to optimize ZAO newsletter content"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        
    def analyze_trending_topics(self, days_back: int = 30) -> Dict:
        """Analyze trending topics from Paragraph data for newsletter content"""
        conn = sqlite3.connect(self.db_path)
        
        # Get recent posts with high engagement indicators
        trending_data = pd.read_sql_query("""
        SELECT 
            title,
            content,
            category,
            author_handle,
            word_count,
            published_at,
            has_paywall,
            tip_enabled,
            token_gated
        FROM posts 
        WHERE published_at > datetime('now', '-{} days')
        ORDER BY word_count DESC, published_at DESC
        """.format(days_back), conn)
        
        conn.close()
        
        # Extract key topics and themes
        topic_analysis = self.extract_newsletter_topics(trending_data)
        
        # Identify content gaps ZAO could fill
        content_opportunities = self.identify_zao_opportunities(trending_data)
        
        # Analyze successful content patterns
        success_patterns = self.analyze_success_patterns(trending_data)
        
        return {
            'trending_topics': topic_analysis,
            'zao_opportunities': content_opportunities,
            'success_patterns': success_patterns,
            'newsletter_recommendations': self.generate_newsletter_recommendations(
                topic_analysis, content_opportunities, success_patterns
            )
        }
    
    def extract_newsletter_topics(self, data: pd.DataFrame) -> Dict:
        """Extract trending topics suitable for newsletter content"""
        
        # Combine all text for analysis
        all_text = ' '.join(data['title'].fillna('') + ' ' + data['content'].fillna(''))
        
        # Key topic extraction patterns
        crypto_topics = re.findall(r'\b(bitcoin|ethereum|defi|nft|dao|web3|crypto|blockchain|token)\b', all_text.lower())
        tech_topics = re.findall(r'\b(ai|artificial intelligence|machine learning|automation|saas|startup|innovation)\b', all_text.lower())
        culture_topics = re.findall(r'\b(creator|community|culture|art|music|design|creative)\b', all_text.lower())
        
        # Count frequency
        crypto_freq = Counter(crypto_topics)
        tech_freq = Counter(tech_topics)
        culture_freq = Counter(culture_topics)
        
        # Category analysis
        category_trends = data['category'].value_counts().to_dict()
        
        return {
            'crypto_trending': dict(crypto_freq.most_common(10)),
            'tech_trending': dict(tech_freq.most_common(10)),
            'culture_trending': dict(culture_freq.most_common(10)),
            'category_popularity': category_trends,
            'hot_topics': self.identify_hot_topics(data)
        }
    
    def identify_hot_topics(self, data: pd.DataFrame) -> List[Dict]:
        """Identify hot topics based on multiple signals"""
        
        hot_topics = []
        
        # Topics with high word count (deep content)
        deep_content = data[data['word_count'] > data['word_count'].quantile(0.7)]
        
        # Topics with monetization (market validation)
        monetized_content = data[data['has_paywall'] == 1]
        
        # Recent high-engagement topics
        recent_content = data[data['published_at'] > (datetime.now() - timedelta(days=7)).isoformat()]
        
        for _, post in deep_content.head(5).iterrows():
            hot_topics.append({
                'title': post['title'],
                'category': post['category'],
                'author': post['author_handle'],
                'word_count': post['word_count'],
                'signal': 'deep_content',
                'newsletter_angle': self.suggest_newsletter_angle(post['title'], post['content'])
            })
        
        return hot_topics
    
    def suggest_newsletter_angle(self, title: str, content: str) -> str:
        """Suggest how ZAO could approach this topic in newsletter"""
        
        title_lower = title.lower()
        content_lower = content.lower()
        
        if 'crypto' in title_lower or 'bitcoin' in title_lower:
            return "ZAO Crypto Perspective: Market analysis with contrarian insights"
        elif 'ai' in title_lower or 'artificial' in title_lower:
            return "ZAO Tech Deep-dive: Practical AI applications for creators"
        elif 'creator' in title_lower or 'community' in title_lower:
            return "ZAO Creator Economy: Behind-the-scenes industry analysis"
        elif 'dao' in title_lower:
            return "ZAO Governance: Real-world DAO implementation insights"
        else:
            return "ZAO Analysis: Unique perspective on emerging trends"
    
    def identify_zao_opportunities(self, data: pd.DataFrame) -> List[Dict]:
        """Identify content opportunities specific to ZAO's voice"""
        
        opportunities = []
        
        # Underrepresented but interesting topics
        category_counts = data['category'].value_counts()
        underrepresented = category_counts[category_counts <= 2]
        
        for category in underrepresented.index:
            category_posts = data[data['category'] == category]
            if len(category_posts) > 0:
                sample_post = category_posts.iloc[0]
                
                opportunities.append({
                    'category': category,
                    'current_coverage': len(category_posts),
                    'opportunity_score': self.calculate_opportunity_score(category, category_posts),
                    'zao_angle': self.generate_zao_angle(category),
                    'sample_title': sample_post['title'],
                    'newsletter_potential': 'high' if len(category_posts) <= 1 else 'medium'
                })
        
        # Sort by opportunity score
        opportunities.sort(key=lambda x: x['opportunity_score'], reverse=True)
        
        return opportunities[:10]
    
    def calculate_opportunity_score(self, category: str, posts: pd.DataFrame) -> float:
        """Calculate opportunity score for ZAO to cover this topic"""
        
        score = 0.0
        
        # Low competition (fewer posts)
        competition_score = max(0, 10 - len(posts)) * 10
        score += competition_score
        
        # High engagement potential (word count, monetization)
        if len(posts) > 0:
            avg_words = posts['word_count'].mean()
            monetization_rate = posts['has_paywall'].mean()
            
            engagement_score = (avg_words / 10) + (monetization_rate * 50)
            score += engagement_score
        
        # ZAO relevance (crypto, tech, creator economy)
        zao_relevant_categories = ['crypto', 'tokens', 'bitcoin', 'culture', 'people', 'ecosystem']
        if category in zao_relevant_categories:
            score += 30
        
        return min(score, 100)
    
    def generate_zao_angle(self, category: str) -> str:
        """Generate ZAO's unique angle for a category"""
        
        angles = {
            'crypto': 'ZAO Crypto Intel: Insider perspective on market movements',
            'tokens': 'ZAO Token Watch: Deep-dive into emerging token economies',
            'bitcoin': 'ZAO Bitcoin Analysis: Technical and cultural implications',
            'culture': 'ZAO Culture Report: How digital culture shapes markets',
            'people': 'ZAO People Spotlight: Builders shaping the future',
            'ecosystem': 'ZAO Ecosystem Map: Connecting the dots in Web3',
            'history': 'ZAO Historical Context: Lessons from crypto history',
            'adoption': 'ZAO Adoption Tracker: Real-world Web3 implementation',
            'trading': 'ZAO Market Intelligence: Data-driven trading insights'
        }
        
        return angles.get(category, f'ZAO {category.title()} Insights: Unique perspective on {category}')
    
    def analyze_success_patterns(self, data: pd.DataFrame) -> Dict:
        """Analyze patterns of successful content for newsletter optimization"""
        
        # Define success metrics
        successful_posts = data[
            (data['word_count'] > data['word_count'].quantile(0.6)) |
            (data['has_paywall'] == 1) |
            (data['tip_enabled'] == 1)
        ]
        
        if len(successful_posts) == 0:
            return {'error': 'No successful posts found'}
        
        # Analyze successful patterns
        patterns = {
            'optimal_length': {
                'avg_words': successful_posts['word_count'].mean(),
                'word_range': f"{successful_posts['word_count'].min()}-{successful_posts['word_count'].max()}",
                'sweet_spot': successful_posts['word_count'].quantile(0.7)
            },
            'successful_categories': successful_posts['category'].value_counts().to_dict(),
            'monetization_patterns': {
                'paywall_rate': successful_posts['has_paywall'].mean(),
                'tip_rate': successful_posts['tip_enabled'].mean(),
                'token_gating_rate': successful_posts['token_gated'].mean()
            },
            'title_patterns': self.analyze_title_patterns(successful_posts),
            'content_themes': self.extract_content_themes(successful_posts)
        }
        
        return patterns
    
    def analyze_title_patterns(self, posts: pd.DataFrame) -> Dict:
        """Analyze successful title patterns"""
        
        titles = posts['title'].fillna('').tolist()
        
        # Common title structures
        question_titles = [t for t in titles if '?' in t]
        how_to_titles = [t for t in titles if t.lower().startswith(('how', 'why', 'what', 'when'))]
        number_titles = [t for t in titles if re.search(r'\d+', t)]
        
        # Title length analysis
        title_lengths = [len(t.split()) for t in titles if t]
        
        return {
            'question_titles_count': len(question_titles),
            'how_to_titles_count': len(how_to_titles),
            'number_titles_count': len(number_titles),
            'avg_title_length': sum(title_lengths) / len(title_lengths) if title_lengths else 0,
            'successful_title_examples': titles[:5],
            'title_recommendations': self.generate_title_recommendations(titles)
        }
    
    def generate_title_recommendations(self, titles: List[str]) -> List[str]:
        """Generate title recommendations for ZAO newsletter"""
        
        return [
            "ZAO Weekly: [Topic] Insights You Won't Find Elsewhere",
            "The ZAO Report: What [Industry] Got Wrong This Week",
            "ZAO Deep Dive: [Number] Trends Shaping [Category]",
            "Behind the Scenes with ZAO: [Creator/Project] Analysis",
            "ZAO Market Intelligence: [Token/Project] Breakdown"
        ]
    
    def extract_content_themes(self, posts: pd.DataFrame) -> Dict:
        """Extract successful content themes"""
        
        all_content = ' '.join(posts['content'].fillna(''))
        
        # Theme extraction
        analysis_words = re.findall(r'\b(analysis|insight|perspective|breakdown|deep.dive|behind.scenes)\b', all_content.lower())
        action_words = re.findall(r'\b(building|creating|developing|launching|implementing)\b', all_content.lower())
        trend_words = re.findall(r'\b(trend|future|emerging|next|evolution|shift)\b', all_content.lower())
        
        return {
            'analysis_focus': len(analysis_words),
            'action_focus': len(action_words),
            'trend_focus': len(trend_words),
            'recommended_themes': [
                'Market Analysis & Insights',
                'Builder Spotlights & Interviews',
                'Trend Identification & Prediction',
                'Behind-the-Scenes Industry Intel',
                'Contrarian Takes & Hot Takes'
            ]
        }
    
    def generate_newsletter_recommendations(self, topics: Dict, opportunities: List[Dict], 
                                         patterns: Dict) -> Dict:
        """Generate specific newsletter recommendations for ZAO"""
        
        recommendations = {
            'content_strategy': [],
            'format_recommendations': [],
            'topic_suggestions': [],
            'optimization_tips': []
        }
        
        # Content strategy based on data
        if patterns.get('optimal_length', {}).get('avg_words', 0) > 300:
            recommendations['content_strategy'].append({
                'strategy': 'Long-form Deep Dives',
                'rationale': f"Successful posts average {patterns['optimal_length']['avg_words']:.0f} words",
                'implementation': 'Create 500-800 word analysis pieces for main newsletter content'
            })
        
        # Format recommendations
        if patterns.get('monetization_patterns', {}).get('paywall_rate', 0) > 0.1:
            recommendations['format_recommendations'].append({
                'format': 'Premium Content Tiers',
                'rationale': 'Successful creators use paywalls effectively',
                'implementation': 'Offer free insights + premium deep-dives'
            })
        
        # Topic suggestions from opportunities
        for opp in opportunities[:5]:
            recommendations['topic_suggestions'].append({
                'topic': opp['category'],
                'zao_angle': opp['zao_angle'],
                'opportunity_score': opp['opportunity_score'],
                'why_now': f"Low competition ({opp['current_coverage']} posts) but high potential"
            })
        
        # Optimization tips
        recommendations['optimization_tips'] = [
            {
                'tip': 'Leverage Crypto Focus',
                'data': f"{topics.get('crypto_trending', {})} trending crypto topics",
                'action': 'Position ZAO as crypto intelligence source'
            },
            {
                'tip': 'Fill Content Gaps',
                'data': f"{len(opportunities)} underserved categories identified",
                'action': 'Create unique content in low-competition areas'
            },
            {
                'tip': 'Optimize for Engagement',
                'data': f"Successful posts use {patterns.get('title_patterns', {}).get('avg_title_length', 5):.0f} word titles",
                'action': 'Craft compelling, data-backed headlines'
            }
        ]
        
        return recommendations
    
    def generate_zao_newsletter_outline(self, analysis_data: Dict) -> Dict:
        """Generate a specific newsletter outline for ZAO based on Paragraph data"""
        
        outline = {
            'newsletter_title': 'ZAO Weekly Intelligence Report',
            'sections': [],
            'content_calendar': [],
            'success_metrics': []
        }
        
        # Main sections based on data
        trending = analysis_data.get('trending_topics', {})
        opportunities = analysis_data.get('zao_opportunities', [])
        
        # Section 1: Market Intelligence
        outline['sections'].append({
            'section': 'ZAO Market Intelligence',
            'content': 'Weekly crypto/Web3 market analysis with contrarian insights',
            'data_source': f"Based on {len(trending.get('crypto_trending', {}))} trending crypto topics",
            'word_target': '200-300 words'
        })
        
        # Section 2: Builder Spotlight
        outline['sections'].append({
            'section': 'Builder Spotlight',
            'content': 'Deep-dive on emerging creators/projects',
            'data_source': 'Paragraph creator network analysis',
            'word_target': '300-400 words'
        })
        
        # Section 3: Opportunity Radar
        outline['sections'].append({
            'section': 'ZAO Opportunity Radar',
            'content': 'Underexplored topics and market gaps',
            'data_source': f"{len(opportunities)} content opportunities identified",
            'word_target': '150-200 words'
        })
        
        # Content calendar
        for i, opp in enumerate(opportunities[:4], 1):
            outline['content_calendar'].append({
                'week': i,
                'main_topic': opp['category'],
                'zao_angle': opp['zao_angle'],
                'opportunity_score': opp['opportunity_score']
            })
        
        # Success metrics
        outline['success_metrics'] = [
            'Newsletter open rates > 40%',
            'Click-through rates > 8%',
            'Subscriber growth > 10% monthly',
            'Premium conversion > 5%',
            'Social shares > 20 per issue'
        ]
        
        return outline
    
    def export_zao_analysis(self) -> str:
        """Export comprehensive ZAO newsletter analysis"""
        
        print("📧 Generating ZAO Newsletter Analysis...")
        
        # Run complete analysis
        analysis = self.analyze_trending_topics(30)
        newsletter_outline = self.generate_zao_newsletter_outline(analysis)
        
        # Compile report
        zao_report = {
            'generated_at': datetime.now().isoformat(),
            'report_type': 'zao_newsletter_optimization',
            'paragraph_data_analysis': analysis,
            'newsletter_outline': newsletter_outline,
            'immediate_actions': [
                {
                    'action': 'Launch ZAO Weekly Intelligence Report',
                    'timeline': '2 weeks',
                    'priority': 'high'
                },
                {
                    'action': 'Create premium content tier',
                    'timeline': '1 month',
                    'priority': 'medium'
                },
                {
                    'action': 'Establish ZAO as crypto intelligence source',
                    'timeline': '6 weeks',
                    'priority': 'high'
                }
            ],
            'content_opportunities': analysis['zao_opportunities'][:10],
            'success_framework': {
                'content_pillars': ['Market Intelligence', 'Builder Spotlights', 'Opportunity Analysis'],
                'unique_positioning': 'Data-driven contrarian insights from Paragraph ecosystem',
                'target_audience': 'Web3 builders, investors, and power users',
                'competitive_advantage': 'Real-time Paragraph data + ZAO insider perspective'
            }
        }
        
        # Save report
        filename = f"zao_newsletter_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(zao_report, f, indent=2, default=str)
        
        print(f"📄 ZAO analysis saved: {filename}")
        return filename

def main():
    """Run ZAO newsletter analysis"""
    analyzer = ZAONewsletterAnalyzer()
    
    print("📧 ZAO Newsletter Optimization Analysis")
    print("=" * 50)
    
    # Run analysis
    analysis = analyzer.analyze_trending_topics(30)
    
    # Show trending topics
    print(f"\n🔥 Trending Topics for ZAO Newsletter:")
    trending = analysis['trending_topics']
    
    print(f"  Crypto Topics: {list(trending['crypto_trending'].keys())[:5]}")
    print(f"  Tech Topics: {list(trending['tech_trending'].keys())[:5]}")
    print(f"  Culture Topics: {list(trending['culture_trending'].keys())[:5]}")
    
    # Show opportunities
    print(f"\n🎯 ZAO Content Opportunities:")
    for i, opp in enumerate(analysis['zao_opportunities'][:5], 1):
        print(f"  {i}. {opp['category']} - Score: {opp['opportunity_score']:.1f}")
        print(f"     Angle: {opp['zao_angle']}")
    
    # Newsletter recommendations
    print(f"\n📧 Newsletter Recommendations:")
    recs = analysis['newsletter_recommendations']
    
    for strategy in recs['content_strategy'][:2]:
        print(f"  • {strategy['strategy']}: {strategy['implementation']}")
    
    # Generate full report
    print(f"\n📄 Generating Complete ZAO Analysis...")
    report_file = analyzer.export_zao_analysis()
    
    print(f"\n✅ ZAO Newsletter Analysis Complete!")
    print(f"📧 Optimization report: {report_file}")

if __name__ == "__main__":
    main()
