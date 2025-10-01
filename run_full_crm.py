#!/usr/bin/env python3
"""
Full CRM System Runner
Orchestrates the complete Paragraph CRM analysis pipeline
"""

import os
import sys
import time
from datetime import datetime, timedelta
from paragraph_crm import ParagraphCRM
from token_analyzer import TokenAnalyzer
from remix_tracker import RemixTracker
from crm_dashboard import CRMDashboard

class FullCRMRunner:
    """Orchestrates complete CRM analysis pipeline"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.crm = ParagraphCRM(db_path)
        self.token_analyzer = TokenAnalyzer(db_path)
        self.remix_tracker = RemixTracker(db_path)
        self.dashboard = CRMDashboard(db_path)
        
    def run_full_analysis(self, remix_launch_date: str = "2023-01-01"):
        """Run complete CRM analysis pipeline"""
        print("🚀 Starting Full Paragraph CRM Analysis")
        print("=" * 60)
        
        start_time = time.time()
        
        # Step 1: Historical data collection
        print("\n📚 Step 1: Collecting Historical Posts")
        print("-" * 40)
        remix_date = datetime.strptime(remix_launch_date, "%Y-%m-%d")
        self.crm.fetch_historical_posts(remix_date, batch_size=100)
        
        # Step 2: Token analysis
        print("\n🪙 Step 2: Analyzing Token Ecosystem")
        print("-" * 40)
        self.analyze_token_ecosystem()
        
        # Step 3: Remix tracking
        print("\n🔄 Step 3: Tracking Remix Patterns")
        print("-" * 40)
        self.remix_tracker.detect_remixes(lookback_days=90)
        self.remix_tracker.calculate_viral_scores()
        
        # Step 4: Generate comprehensive analytics
        print("\n📊 Step 4: Generating Analytics Dashboard")
        print("-" * 40)
        self.generate_comprehensive_report()
        
        elapsed = time.time() - start_time
        print(f"\n✅ Analysis Complete! ({elapsed:.1f} seconds)")
        print(f"📁 Database: {self.db_path}")
        
    def analyze_token_ecosystem(self):
        """Analyze the token ecosystem"""
        # Get trending tokens
        trending = self.token_analyzer.get_trending_tokens(60)
        print(f"📈 Found {len(trending)} trending tokens")
        
        # Analyze top creators for token activity
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT DISTINCT author_wallet 
        FROM posts 
        WHERE (content LIKE '%$%' OR content LIKE '%token%')
        LIMIT 50
        """)
        
        token_creators = cursor.fetchall()
        conn.close()
        
        print(f"🎯 Analyzing {len(token_creators)} token-active creators...")
        
        for (wallet,) in token_creators[:10]:  # Analyze top 10 to avoid rate limits
            try:
                portfolio = self.token_analyzer.analyze_creator_portfolio(wallet)
                if portfolio['tokens_found'] > 0:
                    print(f"  💰 {wallet[:8]}... - {portfolio['tokens_found']} tokens")
            except Exception as e:
                print(f"  ❌ Error analyzing {wallet[:8]}...: {e}")
            
            time.sleep(0.5)  # Rate limiting
    
    def generate_comprehensive_report(self):
        """Generate comprehensive CRM report"""
        # Platform overview
        overview = self.dashboard.get_platform_overview()
        
        # Token ecosystem
        token_data = self.dashboard.analyze_token_ecosystem()
        
        # Remix analytics
        remix_data = self.remix_tracker.get_remix_analytics()
        
        # Generate insights
        insights = self.dashboard.generate_insights()
        
        # Create summary report
        report = {
            'generated_at': datetime.now().isoformat(),
            'platform_overview': overview,
            'token_ecosystem': token_data,
            'remix_analytics': remix_data,
            'insights': insights
        }
        
        # Save report
        import json
        report_file = f"paragraph_crm_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📄 Report saved: {report_file}")
        
        # Print summary
        self.print_summary(overview, token_data, remix_data, insights)
    
    def print_summary(self, overview, token_data, remix_data, insights):
        """Print executive summary"""
        print("\n" + "="*60)
        print("📋 EXECUTIVE SUMMARY")
        print("="*60)
        
        stats = overview.get('total_stats', {})
        
        print(f"\n🏢 PLATFORM METRICS:")
        print(f"  📝 Total Posts: {stats.get('total_posts', 0):,}")
        print(f"  👥 Unique Creators: {stats.get('unique_creators', 0):,}")
        print(f"  📖 Publications: {stats.get('unique_publications', 0):,}")
        print(f"  📊 Avg Words/Post: {stats.get('avg_word_count') or 0:.0f}")
        print(f"  💰 Monetized Posts: {stats.get('paywall_posts', 0):,}")
        
        print(f"\n🪙 TOKEN ECOSYSTEM:")
        trending = token_data.get('trending_tokens', [])
        print(f"  📈 Trending Tokens: {len(trending)}")
        
        if trending:
            print(f"  🔥 Top Token: ${trending[0]['symbol']} ({trending[0]['mentions']} mentions)")
        
        token_creators = token_data.get('top_token_creators', [])
        print(f"  👑 Token-Active Creators: {len(token_creators)}")
        
        print(f"\n🔄 REMIX ACTIVITY:")
        print(f"  🔁 Total Remixes: {remix_data.get('total_remixes', 0):,}")
        print(f"  📄 Posts Remixed: {remix_data.get('posts_remixed', 0):,}")
        print(f"  👥 Active Remixers: {remix_data.get('active_remixers', 0):,}")
        
        viral_posts = remix_data.get('viral_posts', [])
        if viral_posts:
            top_viral = viral_posts[0]
            print(f"  🔥 Top Viral Post: '{top_viral['title'][:40]}...' (Score: {top_viral['viral_score']:.1f})")
        
        print(f"\n💡 KEY INSIGHTS:")
        for insight in insights[:5]:
            print(f"  {insight}")
        
        print(f"\n🎯 RECOMMENDATIONS:")
        
        # Generate recommendations based on data
        recommendations = []
        
        if stats.get('paywall_posts', 0) / max(stats.get('total_posts', 1), 1) < 0.1:
            recommendations.append("💰 Increase creator monetization education - low paywall adoption")
        
        if remix_data.get('total_remixes', 0) < stats.get('total_posts', 0) * 0.1:
            recommendations.append("🔄 Promote remix features - low engagement with remixing")
        
        if len(trending) > 10:
            recommendations.append("🪙 Leverage token community - high crypto engagement")
        
        if not recommendations:
            recommendations.append("✅ Platform metrics look healthy - continue current strategy")
        
        for rec in recommendations:
            print(f"  {rec}")
    
    def export_creator_profiles(self, top_n: int = 50):
        """Export detailed profiles for top creators"""
        print(f"\n📤 Exporting top {top_n} creator profiles...")
        
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get top creators by post count
        cursor.execute("""
        SELECT author_wallet, author_handle, COUNT(*) as posts
        FROM posts 
        WHERE author_wallet != ''
        GROUP BY author_wallet, author_handle
        ORDER BY posts DESC
        LIMIT ?
        """, (top_n,))
        
        top_creators = cursor.fetchall()
        conn.close()
        
        exported_count = 0
        
        for wallet, handle, post_count in top_creators:
            try:
                filename = self.dashboard.export_creator_data(wallet, 'json')
                print(f"  ✅ {handle or wallet[:8]}... - {post_count} posts -> {filename}")
                exported_count += 1
            except Exception as e:
                print(f"  ❌ Error exporting {handle or wallet[:8]}...: {e}")
        
        print(f"📁 Exported {exported_count} creator profiles")

def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Paragraph CRM Full Analysis')
    parser.add_argument('--remix-launch-date', default='2023-01-01',
                       help='Date when remix feature launched (YYYY-MM-DD)')
    parser.add_argument('--export-creators', type=int, default=0,
                       help='Number of top creators to export (0 = skip)')
    parser.add_argument('--db-path', default='paragraph_crm.db',
                       help='Database file path')
    
    args = parser.parse_args()
    
    # Initialize runner
    runner = FullCRMRunner(args.db_path)
    
    # Run full analysis
    runner.run_full_analysis(args.remix_launch_date)
    
    # Export creator profiles if requested
    if args.export_creators > 0:
        runner.export_creator_profiles(args.export_creators)
    
    print(f"\n🎉 CRM Analysis Complete!")
    print(f"📊 View results in: {args.db_path}")
    print(f"📄 Check generated JSON reports")

if __name__ == "__main__":
    main()
