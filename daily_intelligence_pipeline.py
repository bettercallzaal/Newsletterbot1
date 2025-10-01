#!/usr/bin/env python3
"""
ZAO Daily Intelligence Pipeline
Comprehensive daily automation system integrating all intelligence components
"""

import json
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import logging
import os

@dataclass
class DailyIntelligenceReport:
    """Daily intelligence report structure"""
    date: str
    ecosystem_health: Dict[str, Any]
    market_signals: List[Dict[str, Any]]
    competitive_intelligence: Dict[str, Any]
    content_opportunities: List[Dict[str, Any]]
    creator_insights: Dict[str, Any]
    strategic_recommendations: List[Dict[str, Any]]
    execution_priorities: List[Dict[str, Any]]
    kpi_tracking: Dict[str, Any]

@dataclass
class AutomationTask:
    """Automation task definition"""
    name: str
    script: str
    priority: int
    timeout: int
    retry_count: int
    dependencies: List[str]
    output_file: Optional[str]

class DailyIntelligencePipeline:
    """Comprehensive daily intelligence automation system"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.execution_log = []
        self.daily_metrics = {}
        self.setup_logging()
        
        # Define automation tasks in execution order
        self.automation_tasks = [
            AutomationTask(
                name="System Health Check",
                script="view_crm_status.py",
                priority=1,
                timeout=30,
                retry_count=2,
                dependencies=[],
                output_file="daily_system_status.json"
            ),
            AutomationTask(
                name="Data Collection Enhancement",
                script="enhanced_data_collector.py",
                priority=2,
                timeout=120,
                retry_count=3,
                dependencies=["System Health Check"],
                output_file="daily_data_collection.json"
            ),
            AutomationTask(
                name="Advanced Market Intelligence",
                script="advanced_market_intelligence.py",
                priority=3,
                timeout=180,
                retry_count=2,
                dependencies=["Data Collection Enhancement"],
                output_file="daily_market_intelligence.json"
            ),
            AutomationTask(
                name="Competitive Intelligence",
                script="competitive_intelligence_tracker.py",
                priority=4,
                timeout=120,
                retry_count=2,
                dependencies=["Advanced Market Intelligence"],
                output_file="daily_competitive_intelligence.json"
            ),
            AutomationTask(
                name="Music Market Analysis",
                script="music_market_analyzer.py",
                priority=5,
                timeout=90,
                retry_count=2,
                dependencies=["Competitive Intelligence"],
                output_file="daily_music_analysis.json"
            ),
            AutomationTask(
                name="Content Generation",
                script="paragraph_publisher.py",
                priority=6,
                timeout=150,
                retry_count=2,
                dependencies=["Music Market Analysis"],
                output_file="daily_content_generation.json"
            ),
            AutomationTask(
                name="Live Content Monitoring",
                script="live_monitor.py",
                priority=7,
                timeout=60,
                retry_count=1,
                dependencies=[],
                output_file="daily_live_monitoring.json"
            )
        ]
    
    def setup_logging(self):
        """Setup logging for the pipeline"""
        log_filename = f"daily_intelligence_{datetime.now().strftime('%Y%m%d')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def execute_daily_pipeline(self) -> DailyIntelligenceReport:
        """Execute complete daily intelligence pipeline"""
        
        start_time = datetime.now()
        self.logger.info("🚀 Starting ZAO Daily Intelligence Pipeline")
        
        # Initialize daily report
        daily_report = DailyIntelligenceReport(
            date=start_time.strftime('%Y-%m-%d'),
            ecosystem_health={},
            market_signals=[],
            competitive_intelligence={},
            content_opportunities=[],
            creator_insights={},
            strategic_recommendations=[],
            execution_priorities=[],
            kpi_tracking={}
        )
        
        # Execute automation tasks
        task_results = {}
        for task in self.automation_tasks:
            result = self.execute_automation_task(task)
            task_results[task.name] = result
            
            # Update daily report with task results
            self.update_daily_report(daily_report, task.name, result)
        
        # Generate consolidated intelligence
        self.consolidate_intelligence(daily_report, task_results)
        
        # Generate execution priorities
        daily_report.execution_priorities = self.generate_execution_priorities(daily_report)
        
        # Update KPI tracking
        daily_report.kpi_tracking = self.update_kpi_tracking(daily_report)
        
        # Save daily report
        self.save_daily_report(daily_report)
        
        execution_time = (datetime.now() - start_time).total_seconds()
        self.logger.info(f"✅ Daily Intelligence Pipeline completed in {execution_time:.1f} seconds")
        
        return daily_report
    
    def execute_automation_task(self, task: AutomationTask) -> Dict[str, Any]:
        """Execute individual automation task"""
        
        self.logger.info(f"📊 Executing: {task.name}")
        
        # Check dependencies
        if not self.check_dependencies(task):
            self.logger.warning(f"⚠️ Dependencies not met for {task.name}")
            return {'status': 'skipped', 'reason': 'dependencies_not_met'}
        
        # Execute task with retries
        for attempt in range(task.retry_count + 1):
            try:
                result = subprocess.run(
                    [sys.executable, task.script],
                    capture_output=True,
                    text=True,
                    timeout=task.timeout,
                    cwd=os.getcwd()
                )
                
                if result.returncode == 0:
                    self.logger.info(f"✅ {task.name} completed successfully")
                    
                    # Parse output if available
                    output_data = self.parse_task_output(task, result.stdout)
                    
                    return {
                        'status': 'success',
                        'output': output_data,
                        'execution_time': time.time(),
                        'attempt': attempt + 1
                    }
                else:
                    self.logger.warning(f"⚠️ {task.name} failed (attempt {attempt + 1}): {result.stderr}")
                    
            except subprocess.TimeoutExpired:
                self.logger.warning(f"⏰ {task.name} timed out (attempt {attempt + 1})")
            except Exception as e:
                self.logger.error(f"❌ {task.name} error (attempt {attempt + 1}): {str(e)}")
        
        return {'status': 'failed', 'attempts': task.retry_count + 1}
    
    def check_dependencies(self, task: AutomationTask) -> bool:
        """Check if task dependencies are satisfied"""
        for dep in task.dependencies:
            if dep not in [log['task'] for log in self.execution_log if log['status'] == 'success']:
                return False
        return True
    
    def parse_task_output(self, task: AutomationTask, output: str) -> Dict[str, Any]:
        """Parse task output for relevant data"""
        
        parsed_data = {
            'raw_output': output,
            'key_metrics': {},
            'insights': [],
            'recommendations': []
        }
        
        # Task-specific parsing
        if 'system_status' in task.name.lower():
            parsed_data['key_metrics'] = self.parse_system_status(output)
        elif 'market_intelligence' in task.name.lower():
            parsed_data['insights'] = self.parse_market_insights(output)
        elif 'competitive' in task.name.lower():
            parsed_data['competitive_data'] = self.parse_competitive_data(output)
        elif 'content' in task.name.lower():
            parsed_data['content_metrics'] = self.parse_content_metrics(output)
        
        return parsed_data
    
    def parse_system_status(self, output: str) -> Dict[str, Any]:
        """Parse system status output"""
        metrics = {}
        lines = output.split('\n')
        
        for line in lines:
            if 'Total Posts:' in line:
                metrics['total_posts'] = int(line.split(':')[1].strip())
            elif 'Unique Creators:' in line:
                metrics['unique_creators'] = int(line.split(':')[1].strip())
            elif 'Publications:' in line:
                metrics['publications'] = int(line.split(':')[1].strip())
        
        return metrics
    
    def parse_market_insights(self, output: str) -> List[str]:
        """Parse market intelligence insights"""
        insights = []
        lines = output.split('\n')
        
        for line in lines:
            if line.strip().startswith('•') or line.strip().startswith('-'):
                insights.append(line.strip())
        
        return insights[:10]  # Top 10 insights
    
    def parse_competitive_data(self, output: str) -> Dict[str, Any]:
        """Parse competitive intelligence data"""
        data = {}
        lines = output.split('\n')
        
        for line in lines:
            if 'Market Size:' in line:
                data['market_size'] = line.split(':')[1].strip()
            elif 'Growth Rate:' in line:
                data['growth_rate'] = line.split(':')[1].strip()
            elif 'ZAO Opportunity:' in line:
                data['opportunity_level'] = line.split(':')[1].strip()
        
        return data
    
    def parse_content_metrics(self, output: str) -> Dict[str, Any]:
        """Parse content generation metrics"""
        metrics = {}
        lines = output.split('\n')
        
        for line in lines:
            if 'content opportunities' in line.lower():
                try:
                    metrics['opportunities_found'] = int(line.split()[1])
                except:
                    metrics['opportunities_found'] = 0
            elif 'newsletter' in line.lower() and 'generated' in line.lower():
                metrics['newsletter_generated'] = True
        
        return metrics
    
    def update_daily_report(self, report: DailyIntelligenceReport, task_name: str, result: Dict[str, Any]):
        """Update daily report with task results"""
        
        if result['status'] != 'success':
            return
        
        output_data = result.get('output', {})
        
        # Update report sections based on task
        if 'system' in task_name.lower():
            report.ecosystem_health.update(output_data.get('key_metrics', {}))
        elif 'market_intelligence' in task_name.lower():
            report.market_signals.extend(output_data.get('insights', []))
        elif 'competitive' in task_name.lower():
            report.competitive_intelligence.update(output_data.get('competitive_data', {}))
        elif 'content' in task_name.lower():
            if output_data.get('content_metrics', {}).get('opportunities_found', 0) > 0:
                report.content_opportunities.append({
                    'source': task_name,
                    'count': output_data['content_metrics']['opportunities_found'],
                    'timestamp': datetime.now().isoformat()
                })
    
    def consolidate_intelligence(self, report: DailyIntelligenceReport, task_results: Dict[str, Any]):
        """Consolidate intelligence from all tasks"""
        
        # Generate strategic recommendations based on all data
        recommendations = []
        
        # Ecosystem health recommendations
        if report.ecosystem_health.get('total_posts', 0) < 50:
            recommendations.append({
                'type': 'content_scaling',
                'priority': 'high',
                'description': 'Scale content collection to reach 50+ posts for better analysis',
                'timeline': '1-2 weeks'
            })
        
        # Market signal recommendations
        if len(report.market_signals) > 5:
            recommendations.append({
                'type': 'signal_analysis',
                'priority': 'medium',
                'description': 'Multiple market signals detected - deep analysis recommended',
                'timeline': '3-5 days'
            })
        
        # Competitive intelligence recommendations
        if report.competitive_intelligence.get('opportunity_level') == 'Very High':
            recommendations.append({
                'type': 'market_entry',
                'priority': 'high',
                'description': 'High market opportunity - accelerate execution timeline',
                'timeline': 'immediate'
            })
        
        report.strategic_recommendations = recommendations
    
    def generate_execution_priorities(self, report: DailyIntelligenceReport) -> List[Dict[str, Any]]:
        """Generate daily execution priorities"""
        
        priorities = []
        
        # High priority: System health issues
        if report.ecosystem_health.get('total_posts', 0) == 0:
            priorities.append({
                'priority': 1,
                'task': 'Fix data collection system',
                'urgency': 'critical',
                'estimated_time': '2-4 hours'
            })
        
        # Medium priority: Content opportunities
        if report.content_opportunities:
            priorities.append({
                'priority': 2,
                'task': 'Execute content generation and publishing',
                'urgency': 'high',
                'estimated_time': '1-2 hours'
            })
        
        # Low priority: Strategic analysis
        if report.strategic_recommendations:
            priorities.append({
                'priority': 3,
                'task': 'Review and implement strategic recommendations',
                'urgency': 'medium',
                'estimated_time': '30-60 minutes'
            })
        
        return priorities
    
    def update_kpi_tracking(self, report: DailyIntelligenceReport) -> Dict[str, Any]:
        """Update KPI tracking metrics"""
        
        current_date = datetime.now().strftime('%Y-%m-%d')
        
        kpis = {
            'date': current_date,
            'ecosystem_metrics': {
                'total_posts': report.ecosystem_health.get('total_posts', 0),
                'unique_creators': report.ecosystem_health.get('unique_creators', 0),
                'publications': report.ecosystem_health.get('publications', 0)
            },
            'intelligence_metrics': {
                'market_signals_detected': len(report.market_signals),
                'content_opportunities': len(report.content_opportunities),
                'strategic_recommendations': len(report.strategic_recommendations)
            },
            'execution_metrics': {
                'tasks_completed': len([t for t in self.execution_log if t['status'] == 'success']),
                'tasks_failed': len([t for t in self.execution_log if t['status'] == 'failed']),
                'total_execution_time': sum([t.get('execution_time', 0) for t in self.execution_log])
            }
        }
        
        # Save KPIs to database for historical tracking
        self.save_kpis_to_database(kpis)
        
        return kpis
    
    def save_kpis_to_database(self, kpis: Dict[str, Any]):
        """Save KPIs to database for historical tracking"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create KPI table if it doesn't exist
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_kpis (
                date TEXT PRIMARY KEY,
                total_posts INTEGER,
                unique_creators INTEGER,
                publications INTEGER,
                market_signals INTEGER,
                content_opportunities INTEGER,
                strategic_recommendations INTEGER,
                tasks_completed INTEGER,
                tasks_failed INTEGER,
                execution_time REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            
            # Insert daily KPIs
            cursor.execute("""
            INSERT OR REPLACE INTO daily_kpis 
            (date, total_posts, unique_creators, publications, market_signals, 
             content_opportunities, strategic_recommendations, tasks_completed, 
             tasks_failed, execution_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                kpis['date'],
                kpis['ecosystem_metrics']['total_posts'],
                kpis['ecosystem_metrics']['unique_creators'],
                kpis['ecosystem_metrics']['publications'],
                kpis['intelligence_metrics']['market_signals_detected'],
                kpis['intelligence_metrics']['content_opportunities'],
                kpis['intelligence_metrics']['strategic_recommendations'],
                kpis['execution_metrics']['tasks_completed'],
                kpis['execution_metrics']['tasks_failed'],
                kpis['execution_metrics']['total_execution_time']
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error saving KPIs to database: {str(e)}")
    
    def save_daily_report(self, report: DailyIntelligenceReport):
        """Save daily intelligence report"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"daily_intelligence_report_{timestamp}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(asdict(report), f, indent=2, default=str)
            
            self.logger.info(f"📄 Daily report saved: {filename}")
            
        except Exception as e:
            self.logger.error(f"Error saving daily report: {str(e)}")
    
    def generate_daily_summary(self, report: DailyIntelligenceReport) -> str:
        """Generate human-readable daily summary"""
        
        summary = f"""
🎵 ZAO Daily Intelligence Summary - {report.date}
{'=' * 60}

📊 ECOSYSTEM HEALTH
• Total Posts: {report.ecosystem_health.get('total_posts', 0)}
• Active Creators: {report.ecosystem_health.get('unique_creators', 0)}
• Publications: {report.ecosystem_health.get('publications', 0)}

📡 MARKET SIGNALS
• Signals Detected: {len(report.market_signals)}
• Content Opportunities: {len(report.content_opportunities)}

🎯 STRATEGIC RECOMMENDATIONS
• High Priority Actions: {len([r for r in report.strategic_recommendations if r.get('priority') == 'high'])}
• Medium Priority Actions: {len([r for r in report.strategic_recommendations if r.get('priority') == 'medium'])}

⚡ EXECUTION PRIORITIES
"""
        
        for i, priority in enumerate(report.execution_priorities[:3], 1):
            summary += f"• {i}. {priority['task']} ({priority['urgency']})\n"
        
        summary += f"""
📈 KPI TRACKING
• Tasks Completed: {report.kpi_tracking.get('execution_metrics', {}).get('tasks_completed', 0)}
• Intelligence Quality: {len(report.market_signals) + len(report.content_opportunities)} insights generated

🚀 READY FOR EXECUTION!
"""
        
        return summary

def main():
    """Run daily intelligence pipeline"""
    
    print("🎵 ZAO Daily Intelligence Pipeline")
    print("=" * 60)
    
    pipeline = DailyIntelligencePipeline()
    
    # Execute daily pipeline
    daily_report = pipeline.execute_daily_pipeline()
    
    # Display summary
    summary = pipeline.generate_daily_summary(daily_report)
    print(summary)
    
    print("🎵 Daily intelligence pipeline complete!")
    print("Ready to dominate the onchain music space! 🚀")

if __name__ == "__main__":
    main()
