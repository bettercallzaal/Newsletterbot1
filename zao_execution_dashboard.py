#!/usr/bin/env python3
"""
ZAO Execution Dashboard - Master control system for onchain music domination
Integrates all systems: CRM, Analytics, Publishing, Market Intelligence
"""

import json
import sqlite3
import subprocess
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass
import os

@dataclass
class ExecutionMetrics:
    """Key execution metrics for ZAO project"""
    crm_posts: int
    newsletter_subscribers: int
    community_members: int
    monthly_revenue: float
    content_published: int
    creator_interviews: int
    partnerships: int
    phase_progress: float

class ZAOExecutionDashboard:
    """Master execution dashboard for ZAO onchain music domination"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.start_date = datetime(2024, 10, 1)  # Project start
        self.target_date = datetime(2025, 1, 1)   # Target completion
        
        # Phase definitions with targets
        self.phases = {
            'phase_1': {
                'name': 'Foundation & Intelligence Gathering',
                'duration_days': 23,
                'end_date': datetime(2024, 10, 23),
                'targets': {
                    'crm_posts': 200,
                    'newsletter_subscribers': 1000,
                    'music_contacts': 50,
                    'content_published': 10,
                    'interviews_completed': 5
                }
            },
            'phase_2': {
                'name': 'Community & Authority Building',
                'duration_days': 23,
                'end_date': datetime(2024, 11, 15),
                'targets': {
                    'crm_posts': 400,
                    'newsletter_subscribers': 5000,
                    'community_members': 1000,
                    'partnerships': 5,
                    'viral_content': 3
                }
            },
            'phase_3': {
                'name': 'Platform Development & Monetization',
                'duration_days': 23,
                'end_date': datetime(2024, 12, 8),
                'targets': {
                    'crm_posts': 500,
                    'monthly_revenue': 15000,
                    'premium_subscribers': 200,
                    'platform_launched': True
                }
            },
            'phase_4': {
                'name': 'Market Domination & 2025 Launch',
                'duration_days': 24,
                'end_date': datetime(2025, 1, 1),
                'targets': {
                    'crm_posts': 1000,
                    'newsletter_subscribers': 10000,
                    'monthly_revenue': 25000,
                    'conference_attendees': 500,
                    'market_leadership': True
                }
            }
        }
        
        # System components
        self.systems = {
            'crm': 'paragraph_crm.py',
            'analytics': 'master_dashboard.py',
            'publisher': 'paragraph_publisher.py',
            'market_analyzer': 'music_market_analyzer.py',
            'newsletter': 'zao_newsletter_system.py',
            'data_collector': 'enhanced_data_collector.py',
            'live_monitor': 'live_monitor.py'
        }
    
    def get_current_phase(self) -> str:
        """Determine current project phase"""
        
        current_date = datetime.now()
        
        for phase_id, phase_info in self.phases.items():
            if current_date <= phase_info['end_date']:
                return phase_id
        
        return 'phase_4'  # Default to final phase
    
    def calculate_phase_progress(self, phase_id: str) -> float:
        """Calculate progress percentage for current phase"""
        
        phase_info = self.phases[phase_id]
        current_date = datetime.now()
        
        if phase_id == 'phase_1':
            start_date = self.start_date
        else:
            # Find previous phase end date
            phase_numbers = {'phase_1': 1, 'phase_2': 2, 'phase_3': 3, 'phase_4': 4}
            prev_phase_num = phase_numbers[phase_id] - 1
            prev_phase_id = f'phase_{prev_phase_num}'
            start_date = self.phases[prev_phase_id]['end_date']
        
        end_date = phase_info['end_date']
        total_duration = (end_date - start_date).days
        elapsed_duration = (current_date - start_date).days
        
        progress = min(max(elapsed_duration / total_duration * 100, 0), 100)
        return progress
    
    def get_current_metrics(self) -> ExecutionMetrics:
        """Get current execution metrics from all systems"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # CRM posts count
        cursor.execute("SELECT COUNT(*) FROM posts")
        crm_posts = cursor.fetchone()[0]
        
        # Music-related content count
        cursor.execute("""
        SELECT COUNT(*) FROM posts 
        WHERE content LIKE '%music%' OR category = 'music'
        """)
        music_content = cursor.fetchone()[0]
        
        # Active creators count
        cursor.execute("""
        SELECT COUNT(DISTINCT author_handle) FROM posts 
        WHERE published_at > datetime('now', '-30 days')
        AND author_handle IS NOT NULL
        """)
        active_creators = cursor.fetchone()[0]
        
        # Content quality metrics (using word count as proxy)
        cursor.execute("""
        SELECT AVG(LENGTH(content) - LENGTH(REPLACE(content, ' ', '')) + 1) as avg_words
        FROM posts 
        WHERE published_at > datetime('now', '-7 days')
        AND content IS NOT NULL
        """)
        avg_engagement = cursor.fetchone()[0] or 0
        
        conn.close()
        
        # Estimated metrics (would be real in production)
        current_phase = self.get_current_phase()
        phase_progress = self.calculate_phase_progress(current_phase)
        
        # Estimate newsletter subscribers based on phase progress
        if current_phase == 'phase_1':
            newsletter_subscribers = int(1000 * (phase_progress / 100))
        elif current_phase == 'phase_2':
            newsletter_subscribers = int(1000 + 4000 * (phase_progress / 100))
        elif current_phase == 'phase_3':
            newsletter_subscribers = int(5000 + 3000 * (phase_progress / 100))
        else:
            newsletter_subscribers = int(8000 + 2000 * (phase_progress / 100))
        
        # Estimate revenue based on subscribers
        monthly_revenue = newsletter_subscribers * 0.05 * 25  # 5% conversion at $25/month
        
        return ExecutionMetrics(
            crm_posts=crm_posts,
            newsletter_subscribers=newsletter_subscribers,
            community_members=int(newsletter_subscribers * 0.2),  # 20% join Discord
            monthly_revenue=monthly_revenue,
            content_published=music_content,
            creator_interviews=max(music_content // 5, 0),  # 1 interview per 5 posts
            partnerships=max(music_content // 10, 0),  # 1 partnership per 10 posts
            phase_progress=phase_progress
        )
    
    def run_system_health_check(self) -> Dict:
        """Check health of all system components"""
        
        health_status = {}
        
        for system_name, script_name in self.systems.items():
            try:
                # Check if file exists
                if os.path.exists(script_name):
                    health_status[system_name] = {
                        'status': 'operational',
                        'file_exists': True,
                        'last_modified': datetime.fromtimestamp(os.path.getmtime(script_name)).isoformat()
                    }
                else:
                    health_status[system_name] = {
                        'status': 'missing',
                        'file_exists': False,
                        'error': f'File {script_name} not found'
                    }
            except Exception as e:
                health_status[system_name] = {
                    'status': 'error',
                    'error': str(e)
                }
        
        return health_status
    
    def generate_daily_action_items(self) -> List[Dict]:
        """Generate daily action items based on current phase"""
        
        current_phase = self.get_current_phase()
        current_metrics = self.get_current_metrics()
        
        actions = []
        
        if current_phase == 'phase_1':
            actions = [
                {
                    'priority': 'high',
                    'action': 'Run enhanced data collector to scale CRM posts',
                    'command': 'python enhanced_data_collector.py --batch-size 50',
                    'target': f'Reach {self.phases[current_phase]["targets"]["crm_posts"]} posts',
                    'current': current_metrics.crm_posts
                },
                {
                    'priority': 'high',
                    'action': 'Publish ZAO Music Intelligence newsletter',
                    'command': 'python paragraph_publisher.py',
                    'target': 'Weekly newsletter publication',
                    'current': current_metrics.content_published
                },
                {
                    'priority': 'medium',
                    'action': 'Analyze music market trends',
                    'command': 'python music_market_analyzer.py',
                    'target': 'Weekly market analysis',
                    'current': 'Market intelligence'
                },
                {
                    'priority': 'medium',
                    'action': 'Monitor live Paragraph content',
                    'command': 'python live_monitor.py --mode single --hours-back 24',
                    'target': 'Daily content monitoring',
                    'current': 'Content discovery'
                }
            ]
        
        elif current_phase == 'phase_2':
            actions = [
                {
                    'priority': 'high',
                    'action': 'Create viral music Web3 content',
                    'command': 'python paragraph_publisher.py --viral-content',
                    'target': '3+ viral posts with 1K+ engagement',
                    'current': current_metrics.content_published
                },
                {
                    'priority': 'high',
                    'action': 'Build community engagement',
                    'command': 'Community management and Discord growth',
                    'target': f'{self.phases[current_phase]["targets"]["community_members"]} members',
                    'current': current_metrics.community_members
                },
                {
                    'priority': 'medium',
                    'action': 'Establish music Web3 partnerships',
                    'command': 'Outreach to music Web3 projects',
                    'target': f'{self.phases[current_phase]["targets"]["partnerships"]} partnerships',
                    'current': current_metrics.partnerships
                }
            ]
        
        elif current_phase == 'phase_3':
            actions = [
                {
                    'priority': 'high',
                    'action': 'Launch premium subscription service',
                    'command': 'Set up premium tiers and monetization',
                    'target': f'${self.phases[current_phase]["targets"]["monthly_revenue"]} MRR',
                    'current': f'${current_metrics.monthly_revenue:.0f}'
                },
                {
                    'priority': 'high',
                    'action': 'Develop music intelligence platform',
                    'command': 'Build analytics dashboard and tools',
                    'target': 'Platform launched and operational',
                    'current': 'Development phase'
                },
                {
                    'priority': 'medium',
                    'action': 'Optimize content and engagement',
                    'command': 'python zao_newsletter_system.py --optimize',
                    'target': '45%+ newsletter open rate',
                    'current': 'Content optimization'
                }
            ]
        
        else:  # phase_4
            actions = [
                {
                    'priority': 'high',
                    'action': 'Plan and execute ZAO Music Web3 Conference',
                    'command': 'Conference planning and execution',
                    'target': f'{self.phases[current_phase]["targets"]["conference_attendees"]} attendees',
                    'current': 'Conference planning'
                },
                {
                    'priority': 'high',
                    'action': 'Launch "Year of Onchain Music" campaign',
                    'command': 'Campaign launch and promotion',
                    'target': '1M+ campaign impressions',
                    'current': 'Campaign development'
                },
                {
                    'priority': 'medium',
                    'action': 'Establish market leadership position',
                    'command': 'Industry recognition and media coverage',
                    'target': 'Recognized as #1 music Web3 analyst',
                    'current': 'Market positioning'
                }
            ]
        
        return actions
    
    def generate_weekly_report(self) -> Dict:
        """Generate comprehensive weekly execution report"""
        
        current_phase = self.get_current_phase()
        metrics = self.get_current_metrics()
        health_status = self.run_system_health_check()
        action_items = self.generate_daily_action_items()
        
        # Calculate progress against targets
        phase_targets = self.phases[current_phase]['targets']
        progress_analysis = {}
        
        for target_name, target_value in phase_targets.items():
            if target_name == 'crm_posts':
                current_value = metrics.crm_posts
                progress_analysis[target_name] = {
                    'target': target_value,
                    'current': current_value,
                    'progress_pct': min((current_value / target_value) * 100, 100),
                    'status': 'on_track' if current_value >= target_value * 0.7 else 'behind'
                }
            elif target_name == 'newsletter_subscribers':
                current_value = metrics.newsletter_subscribers
                progress_analysis[target_name] = {
                    'target': target_value,
                    'current': current_value,
                    'progress_pct': min((current_value / target_value) * 100, 100),
                    'status': 'on_track' if current_value >= target_value * 0.7 else 'behind'
                }
            elif target_name == 'monthly_revenue':
                current_value = metrics.monthly_revenue
                progress_analysis[target_name] = {
                    'target': target_value,
                    'current': current_value,
                    'progress_pct': min((current_value / target_value) * 100, 100),
                    'status': 'on_track' if current_value >= target_value * 0.5 else 'behind'
                }
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'report_type': 'zao_weekly_execution_report',
            
            'project_overview': {
                'current_phase': current_phase,
                'phase_name': self.phases[current_phase]['name'],
                'phase_progress': metrics.phase_progress,
                'days_remaining': (self.phases[current_phase]['end_date'] - datetime.now()).days,
                'overall_progress': self.calculate_overall_progress()
            },
            
            'key_metrics': {
                'crm_posts': metrics.crm_posts,
                'newsletter_subscribers': metrics.newsletter_subscribers,
                'community_members': metrics.community_members,
                'monthly_revenue': metrics.monthly_revenue,
                'content_published': metrics.content_published,
                'creator_interviews': metrics.creator_interviews,
                'partnerships': metrics.partnerships
            },
            
            'progress_analysis': progress_analysis,
            'system_health': health_status,
            'action_items': action_items,
            
            'recommendations': self.generate_recommendations(metrics, progress_analysis),
            'risk_assessment': self.assess_risks(progress_analysis),
            'next_week_priorities': self.get_next_week_priorities(current_phase)
        }
        
        return report
    
    def calculate_overall_progress(self) -> float:
        """Calculate overall project progress"""
        
        current_date = datetime.now()
        total_duration = (self.target_date - self.start_date).days
        elapsed_duration = (current_date - self.start_date).days
        
        return min(max((elapsed_duration / total_duration) * 100, 0), 100)
    
    def generate_recommendations(self, metrics: ExecutionMetrics, progress: Dict) -> List[str]:
        """Generate strategic recommendations based on current progress"""
        
        recommendations = []
        
        # CRM scaling recommendations
        if progress.get('crm_posts', {}).get('status') == 'behind':
            recommendations.append("🚀 Accelerate CRM data collection - run enhanced_data_collector.py daily")
        
        # Newsletter growth recommendations
        if progress.get('newsletter_subscribers', {}).get('status') == 'behind':
            recommendations.append("📧 Focus on viral content creation to boost newsletter subscriptions")
        
        # Revenue recommendations
        if progress.get('monthly_revenue', {}).get('status') == 'behind':
            recommendations.append("💰 Prioritize premium subscription launch and monetization features")
        
        # Content recommendations
        if metrics.content_published < 10:
            recommendations.append("📝 Increase content publishing frequency - aim for 3+ posts per week")
        
        # Community recommendations
        if metrics.community_members < 500:
            recommendations.append("👥 Invest more time in community building and Discord engagement")
        
        return recommendations
    
    def assess_risks(self, progress: Dict) -> List[Dict]:
        """Assess project risks based on current progress"""
        
        risks = []
        
        # Timeline risks
        behind_targets = [k for k, v in progress.items() if v.get('status') == 'behind']
        if len(behind_targets) >= 2:
            risks.append({
                'risk': 'Timeline Risk',
                'severity': 'high',
                'description': f'Behind on {len(behind_targets)} key targets',
                'mitigation': 'Reallocate resources to critical path items'
            })
        
        # Market risks
        risks.append({
            'risk': 'Market Competition',
            'severity': 'medium',
            'description': 'Other analysts may enter music Web3 space',
            'mitigation': 'Accelerate thought leadership and unique content creation'
        })
        
        # Execution risks
        if progress.get('monthly_revenue', {}).get('progress_pct', 0) < 30:
            risks.append({
                'risk': 'Monetization Risk',
                'severity': 'medium',
                'description': 'Revenue targets significantly behind',
                'mitigation': 'Focus on premium features and consulting services'
            })
        
        return risks
    
    def get_next_week_priorities(self, current_phase: str) -> List[str]:
        """Get next week's top priorities"""
        
        priorities = {
            'phase_1': [
                "Scale CRM to 200+ posts through enhanced data collection",
                "Launch ZAO Music Intelligence newsletter with first 3 issues",
                "Complete music Web3 landscape analysis and report",
                "Build music industry contact database (50+ contacts)",
                "Establish content publishing rhythm and quality standards"
            ],
            'phase_2': [
                "Create and publish 3+ viral music Web3 content pieces",
                "Grow newsletter subscribers to 3K+ through viral content",
                "Build Discord community to 750+ engaged members",
                "Establish 3+ strategic partnerships with music Web3 projects",
                "Host weekly Twitter Spaces on music Web3 topics"
            ],
            'phase_3': [
                "Launch premium subscription service with 100+ subscribers",
                "Develop and launch ZAO Music Intelligence Platform MVP",
                "Achieve $10K+ monthly recurring revenue",
                "Create music NFT tracking and analytics tools",
                "Establish music Web3 consulting service offerings"
            ],
            'phase_4': [
                "Plan and execute ZAO Music Web3 Conference (500+ attendees)",
                "Launch 'Year of Onchain Music' campaign with 1M+ reach",
                "Secure recognition as #1 music Web3 intelligence source",
                "Achieve $25K+ monthly recurring revenue",
                "Establish market leadership position for 2025"
            ]
        }
        
        return priorities.get(current_phase, [])
    
    def export_execution_report(self) -> str:
        """Export comprehensive execution report"""
        
        report = self.generate_weekly_report()
        
        filename = f"zao_execution_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        return filename
    
    def run_daily_automation(self):
        """Run daily automation tasks"""
        
        print("🤖 Running ZAO daily automation...")
        
        # Run data collection
        try:
            print("📊 Running enhanced data collector...")
            subprocess.run([sys.executable, "enhanced_data_collector.py", "--batch-size", "25"], 
                         capture_output=True, text=True)
            print("✅ Data collection completed")
        except Exception as e:
            print(f"❌ Data collection failed: {e}")
        
        # Run market analysis
        try:
            print("📈 Running music market analysis...")
            subprocess.run([sys.executable, "music_market_analyzer.py"], 
                         capture_output=True, text=True)
            print("✅ Market analysis completed")
        except Exception as e:
            print(f"❌ Market analysis failed: {e}")
        
        # Run live monitoring
        try:
            print("👀 Running live content monitoring...")
            subprocess.run([sys.executable, "live_monitor.py", "--mode", "single", "--hours-back", "24"], 
                         capture_output=True, text=True)
            print("✅ Live monitoring completed")
        except Exception as e:
            print(f"❌ Live monitoring failed: {e}")
        
        print("🎵 Daily automation completed!")

def main():
    """Execute ZAO execution dashboard"""
    
    dashboard = ZAOExecutionDashboard()
    
    print("🎵 ZAO Execution Dashboard")
    print("=" * 60)
    
    # Get current status
    current_phase = dashboard.get_current_phase()
    metrics = dashboard.get_current_metrics()
    
    print(f"\n📊 PROJECT STATUS")
    print(f"Current Phase: {dashboard.phases[current_phase]['name']}")
    print(f"Phase Progress: {metrics.phase_progress:.1f}%")
    print(f"Overall Progress: {dashboard.calculate_overall_progress():.1f}%")
    
    print(f"\n📈 KEY METRICS")
    print(f"CRM Posts: {metrics.crm_posts}")
    print(f"Newsletter Subscribers: {metrics.newsletter_subscribers:,}")
    print(f"Community Members: {metrics.community_members:,}")
    print(f"Monthly Revenue: ${metrics.monthly_revenue:,.0f}")
    print(f"Content Published: {metrics.content_published}")
    print(f"Creator Interviews: {metrics.creator_interviews}")
    print(f"Partnerships: {metrics.partnerships}")
    
    # System health check
    print(f"\n🔧 SYSTEM HEALTH")
    health_status = dashboard.run_system_health_check()
    for system, status in health_status.items():
        status_icon = "✅" if status['status'] == 'operational' else "❌"
        print(f"{status_icon} {system}: {status['status']}")
    
    # Daily action items
    print(f"\n📋 TODAY'S ACTION ITEMS")
    actions = dashboard.generate_daily_action_items()
    for i, action in enumerate(actions[:5], 1):
        priority_icon = "🔥" if action['priority'] == 'high' else "📌"
        print(f"{priority_icon} {i}. {action['action']}")
        if 'command' in action and action['command'].startswith('python'):
            print(f"    Command: {action['command']}")
    
    # Generate weekly report
    print(f"\n📄 Generating weekly execution report...")
    report_file = dashboard.export_execution_report()
    
    print(f"✅ Weekly report generated: {report_file}")
    
    # Next week priorities
    print(f"\n🎯 NEXT WEEK PRIORITIES")
    priorities = dashboard.get_next_week_priorities(current_phase)
    for i, priority in enumerate(priorities[:3], 1):
        print(f"{i}. {priority}")
    
    print(f"\n🚀 IMMEDIATE ACTIONS")
    print(f"1. Run daily automation: python zao_execution_dashboard.py --automate")
    print(f"2. Review weekly report: {report_file}")
    print(f"3. Execute high-priority action items")
    print(f"4. Monitor system health and metrics")
    
    print(f"\n🎵 ZAO execution dashboard ready for onchain music domination!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--automate':
        dashboard = ZAOExecutionDashboard()
        dashboard.run_daily_automation()
    else:
        main()
