#!/usr/bin/env python3
"""
Creator Network Analysis
Maps relationships between creators, identifies collaboration opportunities
"""

import sqlite3
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple, Set
import json
from datetime import datetime
from collections import defaultdict

class CreatorNetworkAnalyzer:
    """Analyze creator networks and relationships"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        
    def build_creator_similarity_network(self) -> nx.Graph:
        """Build network based on creator similarities"""
        conn = sqlite3.connect(self.db_path)
        
        # Get creator data
        creators = pd.read_sql_query("""
        SELECT 
            author_handle,
            author_wallet,
            GROUP_CONCAT(DISTINCT category) as categories,
            COUNT(*) as post_count,
            AVG(word_count) as avg_word_count,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN token_gated = 1 THEN 1 ELSE 0 END) as token_posts
        FROM posts 
        WHERE author_handle != ''
        GROUP BY author_handle, author_wallet
        """, conn)
        
        conn.close()
        
        # Build similarity network
        G = nx.Graph()
        
        # Add nodes (creators)
        for _, creator in creators.iterrows():
            G.add_node(creator['author_handle'], 
                      wallet=creator['author_wallet'],
                      post_count=creator['post_count'],
                      avg_words=creator['avg_word_count'],
                      categories=creator['categories'].split(',') if creator['categories'] else [],
                      paywall_posts=creator['paywall_posts'],
                      token_posts=creator['token_posts'])
        
        # Add edges based on similarity
        creator_list = creators.to_dict('records')
        
        for i, creator1 in enumerate(creator_list):
            for j, creator2 in enumerate(creator_list[i+1:], i+1):
                similarity = self.calculate_creator_similarity(creator1, creator2)
                
                if similarity > 0.3:  # Threshold for connection
                    G.add_edge(creator1['author_handle'], creator2['author_handle'],
                              weight=similarity, similarity=similarity)
        
        return G
    
    def calculate_creator_similarity(self, creator1: Dict, creator2: Dict) -> float:
        """Calculate similarity score between two creators"""
        score = 0.0
        
        # Category overlap
        cats1 = set(creator1['categories'].split(',') if creator1['categories'] else [])
        cats2 = set(creator2['categories'].split(',') if creator2['categories'] else [])
        
        if cats1 and cats2:
            category_similarity = len(cats1.intersection(cats2)) / len(cats1.union(cats2))
            score += category_similarity * 0.4
        
        # Word count similarity
        if creator1['avg_word_count'] and creator2['avg_word_count']:
            word_diff = abs(creator1['avg_word_count'] - creator2['avg_word_count'])
            word_similarity = max(0, 1 - (word_diff / 1000))  # Normalize by 1000 words
            score += word_similarity * 0.2
        
        # Monetization strategy similarity
        mono1 = (creator1['paywall_posts'] > 0, creator1['token_posts'] > 0)
        mono2 = (creator2['paywall_posts'] > 0, creator2['token_posts'] > 0)
        
        mono_similarity = sum(a == b for a, b in zip(mono1, mono2)) / len(mono1)
        score += mono_similarity * 0.2
        
        # Activity level similarity
        activity_diff = abs(creator1['post_count'] - creator2['post_count'])
        activity_similarity = max(0, 1 - (activity_diff / 10))  # Normalize by 10 posts
        score += activity_similarity * 0.2
        
        return score
    
    def find_collaboration_opportunities(self) -> List[Dict]:
        """Find potential collaboration opportunities"""
        G = self.build_creator_similarity_network()
        
        opportunities = []
        
        # Find creators with high similarity but no direct collaboration
        for node1, node2, data in G.edges(data=True):
            if data['similarity'] > 0.5:
                node1_data = G.nodes[node1]
                node2_data = G.nodes[node2]
                
                # Check for complementary strengths
                complementary_score = self.calculate_complementary_score(node1_data, node2_data)
                
                opportunities.append({
                    'creator1': node1,
                    'creator2': node2,
                    'similarity': data['similarity'],
                    'complementary_score': complementary_score,
                    'opportunity_type': self.identify_opportunity_type(node1_data, node2_data),
                    'potential_impact': data['similarity'] * complementary_score
                })
        
        # Sort by potential impact
        opportunities.sort(key=lambda x: x['potential_impact'], reverse=True)
        
        return opportunities[:10]  # Top 10 opportunities
    
    def calculate_complementary_score(self, creator1: Dict, creator2: Dict) -> float:
        """Calculate how complementary two creators are"""
        score = 0.0
        
        # Different category focus (complementary)
        cats1 = set(creator1['categories'])
        cats2 = set(creator2['categories'])
        
        if cats1 and cats2:
            unique_coverage = len(cats1.union(cats2)) / max(len(cats1), len(cats2))
            score += unique_coverage * 0.4
        
        # Different monetization approaches
        mono1 = creator1['paywall_posts'] > 0
        mono2 = creator2['paywall_posts'] > 0
        
        if mono1 != mono2:  # One uses paywalls, other doesn't
            score += 0.3
        
        # Different activity levels (mentor/mentee potential)
        activity_diff = abs(creator1['post_count'] - creator2['post_count'])
        if activity_diff >= 3:  # Significant difference
            score += 0.3
        
        return min(score, 1.0)
    
    def identify_opportunity_type(self, creator1: Dict, creator2: Dict) -> str:
        """Identify the type of collaboration opportunity"""
        
        # Check for mentor/mentee relationship
        if creator1['post_count'] >= creator2['post_count'] * 2:
            return "mentor_mentee"
        elif creator2['post_count'] >= creator1['post_count'] * 2:
            return "mentor_mentee"
        
        # Check for cross-promotion opportunity
        cats1 = set(creator1['categories'])
        cats2 = set(creator2['categories'])
        
        if cats1 and cats2 and len(cats1.intersection(cats2)) > 0:
            return "cross_promotion"
        
        # Check for content collaboration
        if abs(creator1['avg_words'] - creator2['avg_words']) < 200:
            return "content_collaboration"
        
        # Check for monetization partnership
        if (creator1['paywall_posts'] > 0) != (creator2['paywall_posts'] > 0):
            return "monetization_partnership"
        
        return "general_collaboration"
    
    def identify_emerging_creators(self) -> List[Dict]:
        """Identify emerging creators with high potential"""
        conn = sqlite3.connect(self.db_path)
        
        emerging = pd.read_sql_query("""
        SELECT 
            author_handle,
            author_wallet,
            COUNT(*) as post_count,
            AVG(word_count) as avg_word_count,
            COUNT(DISTINCT category) as category_diversity,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts,
            MAX(published_at) as latest_post,
            MIN(published_at) as first_post
        FROM posts 
        WHERE author_handle != ''
        GROUP BY author_handle, author_wallet
        HAVING COUNT(*) >= 2 AND COUNT(*) <= 5  -- Emerging range
        ORDER BY COUNT(*) DESC
        """, conn)
        
        conn.close()
        
        # Calculate potential score
        emerging_creators = []
        
        for _, creator in emerging.iterrows():
            potential_score = (
                creator['category_diversity'] * 10 +  # Topic diversity
                (creator['avg_word_count'] / 100) * 5 +  # Content depth
                (creator['tip_posts'] / creator['post_count']) * 20 +  # Monetization adoption
                creator['post_count'] * 5  # Activity level
            )
            
            emerging_creators.append({
                'handle': creator['author_handle'],
                'wallet': creator['author_wallet'],
                'post_count': creator['post_count'],
                'avg_word_count': creator['avg_word_count'],
                'category_diversity': creator['category_diversity'],
                'monetization_rate': (creator['paywall_posts'] / creator['post_count']) * 100,
                'potential_score': round(potential_score, 2),
                'latest_post': creator['latest_post']
            })
        
        # Sort by potential score
        emerging_creators.sort(key=lambda x: x['potential_score'], reverse=True)
        
        return emerging_creators
    
    def analyze_content_gaps(self) -> Dict:
        """Identify content gaps and opportunities"""
        conn = sqlite3.connect(self.db_path)
        
        # Category coverage analysis
        category_stats = pd.read_sql_query("""
        SELECT 
            category,
            COUNT(*) as post_count,
            COUNT(DISTINCT author_handle) as creator_count,
            AVG(word_count) as avg_word_count,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts
        FROM posts 
        GROUP BY category
        ORDER BY post_count DESC
        """, conn)
        
        # Identify underserved categories
        total_posts = category_stats['post_count'].sum()
        category_stats['market_share'] = (category_stats['post_count'] / total_posts * 100).round(2)
        category_stats['creator_density'] = (category_stats['post_count'] / category_stats['creator_count']).round(2)
        
        # Find gaps
        underserved = category_stats[
            (category_stats['market_share'] < 10) & 
            (category_stats['creator_count'] <= 2)
        ].to_dict('records')
        
        # High-opportunity categories (low competition, decent content)
        opportunities = category_stats[
            (category_stats['creator_count'] <= 3) & 
            (category_stats['avg_word_count'] > 30)
        ].to_dict('records')
        
        conn.close()
        
        return {
            'category_analysis': category_stats.to_dict('records'),
            'underserved_categories': underserved,
            'opportunity_categories': opportunities,
            'insights': {
                'total_categories': len(category_stats),
                'most_competitive': category_stats.loc[category_stats['creator_count'].idxmax(), 'category'],
                'least_competitive': category_stats.loc[category_stats['creator_count'].idxmin(), 'category'],
                'highest_monetization': category_stats.loc[category_stats['paywall_posts'].idxmax(), 'category']
            }
        }
    
    def generate_creator_recommendations(self, creator_handle: str) -> Dict:
        """Generate personalized recommendations for a creator"""
        conn = sqlite3.connect(self.db_path)
        
        # Get creator's current profile
        creator_profile = pd.read_sql_query("""
        SELECT 
            author_handle,
            GROUP_CONCAT(DISTINCT category) as categories,
            COUNT(*) as post_count,
            AVG(word_count) as avg_word_count,
            SUM(CASE WHEN has_paywall = 1 THEN 1 ELSE 0 END) as paywall_posts,
            SUM(CASE WHEN tip_enabled = 1 THEN 1 ELSE 0 END) as tip_posts
        FROM posts 
        WHERE author_handle = ?
        GROUP BY author_handle
        """, conn, params=[creator_handle])
        
        if len(creator_profile) == 0:
            return {"error": f"Creator {creator_handle} not found"}
        
        profile = creator_profile.iloc[0]
        current_categories = set(profile['categories'].split(',') if profile['categories'] else [])
        
        # Find collaboration opportunities
        opportunities = self.find_collaboration_opportunities()
        relevant_collabs = [
            opp for opp in opportunities 
            if creator_handle in [opp['creator1'], opp['creator2']]
        ]
        
        # Content gap analysis
        gaps = self.analyze_content_gaps()
        
        # Recommend new categories
        recommended_categories = []
        for cat in gaps['opportunity_categories']:
            if cat['category'] not in current_categories:
                recommended_categories.append({
                    'category': cat['category'],
                    'opportunity_score': cat['creator_density'],
                    'current_creators': cat['creator_count'],
                    'avg_word_count': cat['avg_word_count']
                })
        
        # Monetization recommendations
        monetization_recs = []
        if profile['paywall_posts'] == 0:
            monetization_recs.append({
                'type': 'paywall',
                'reason': 'No paywall content yet - consider premium content',
                'priority': 'medium'
            })
        
        if profile['tip_posts'] / profile['post_count'] < 0.8:
            monetization_recs.append({
                'type': 'tips',
                'reason': 'Enable tips on more posts for better monetization',
                'priority': 'high'
            })
        
        conn.close()
        
        return {
            'creator': creator_handle,
            'current_profile': {
                'post_count': int(profile['post_count']),
                'categories': list(current_categories),
                'avg_word_count': round(profile['avg_word_count'], 1),
                'monetization_rate': round((profile['paywall_posts'] / profile['post_count']) * 100, 1)
            },
            'collaboration_opportunities': relevant_collabs,
            'recommended_categories': recommended_categories[:3],
            'monetization_recommendations': monetization_recs,
            'growth_insights': {
                'content_consistency': 'good' if profile['post_count'] >= 3 else 'needs_improvement',
                'category_focus': 'diverse' if len(current_categories) > 2 else 'focused',
                'monetization_maturity': 'advanced' if profile['paywall_posts'] > 0 else 'basic'
            }
        }
    
    def export_network_analysis(self) -> str:
        """Export comprehensive network analysis"""
        
        print("🔗 Generating Creator Network Analysis...")
        
        # Build network
        G = self.build_creator_similarity_network()
        
        # Gather all analyses
        collaborations = self.find_collaboration_opportunities()
        emerging = self.identify_emerging_creators()
        gaps = self.analyze_content_gaps()
        
        # Network metrics
        network_metrics = {
            'total_creators': G.number_of_nodes(),
            'total_connections': G.number_of_edges(),
            'average_connections': round(sum(dict(G.degree()).values()) / G.number_of_nodes(), 2) if G.number_of_nodes() > 0 else 0,
            'network_density': round(nx.density(G), 3),
            'connected_components': nx.number_connected_components(G)
        }
        
        # Compile report
        report = {
            'generated_at': datetime.now().isoformat(),
            'report_type': 'creator_network_analysis',
            'network_metrics': network_metrics,
            'collaboration_opportunities': collaborations,
            'emerging_creators': emerging,
            'content_gaps': gaps,
            'network_insights': {
                'most_connected_creator': max(dict(G.degree()).items(), key=lambda x: x[1])[0] if G.number_of_nodes() > 0 else None,
                'collaboration_potential': len(collaborations),
                'emerging_talent_pool': len(emerging),
                'content_opportunity_areas': len(gaps['opportunity_categories'])
            }
        }
        
        # Save report
        filename = f"creator_network_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📄 Network analysis saved: {filename}")
        return filename

def main():
    """Run creator network analysis"""
    analyzer = CreatorNetworkAnalyzer()
    
    print("🔗 Creator Network Analysis")
    print("=" * 50)
    
    # Collaboration opportunities
    print("\n🤝 Collaboration Opportunities")
    collabs = analyzer.find_collaboration_opportunities()
    
    for i, collab in enumerate(collabs[:5], 1):
        print(f"  {i}. @{collab['creator1']} ↔ @{collab['creator2']}")
        print(f"     Type: {collab['opportunity_type']}")
        print(f"     Impact Score: {collab['potential_impact']:.2f}")
    
    # Emerging creators
    print(f"\n🌟 Emerging Creators")
    emerging = analyzer.identify_emerging_creators()
    
    for i, creator in enumerate(emerging[:5], 1):
        print(f"  {i}. @{creator['handle']}")
        print(f"     Posts: {creator['post_count']} | Potential: {creator['potential_score']}")
        print(f"     Categories: {creator['category_diversity']} | Words: {creator['avg_word_count']:.0f}")
    
    # Content gaps
    print(f"\n📊 Content Opportunities")
    gaps = analyzer.analyze_content_gaps()
    
    print(f"  Underserved Categories:")
    for gap in gaps['underserved_categories'][:3]:
        print(f"    • {gap['category']}: {gap['creator_count']} creators, {gap['post_count']} posts")
    
    # Generate comprehensive report
    print(f"\n📄 Generating Network Report...")
    report_file = analyzer.export_network_analysis()
    
    print(f"\n✅ Creator Network Analysis Complete!")
    print(f"🔗 View detailed report: {report_file}")

if __name__ == "__main__":
    main()
