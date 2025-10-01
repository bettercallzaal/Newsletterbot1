#!/usr/bin/env python3
"""
ZAO Music Intelligence System - Deployment Verification Script
Verifies all components are ready for GitHub deployment
"""

import os
import sys
import sqlite3
import json
from datetime import datetime
from pathlib import Path

class DeploymentVerifier:
    """Comprehensive deployment verification for ZAO system"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.verification_results = {
            "timestamp": datetime.now().isoformat(),
            "overall_status": "pending",
            "checks": {}
        }
    
    def verify_core_files(self):
        """Verify all core system files exist"""
        print("🔍 Verifying core system files...")
        
        core_files = [
            # Core Intelligence System
            "daily_intelligence_pipeline.py",
            "advanced_market_intelligence.py",
            "competitive_intelligence_tracker.py",
            "weekly_strategy_optimizer.py",
            "music_market_analyzer.py",
            
            # Data & Analytics
            "paragraph_crm.py",
            "arweave_fetcher.py",
            "advanced_analytics.py",
            "creator_network.py",
            "view_crm_status.py",
            
            # Content & Publishing
            "paragraph_publisher.py",
            "zao_newsletter_system.py",
            "enhanced_response_generator.py",
            "style_analyzer.py",
            "live_monitor.py",
            
            # Database
            "paragraph_crm.db"
        ]
        
        missing_files = []
        for file in core_files:
            if not (self.project_root / file).exists():
                missing_files.append(file)
        
        self.verification_results["checks"]["core_files"] = {
            "status": "pass" if not missing_files else "fail",
            "total_files": len(core_files),
            "missing_files": missing_files,
            "found_files": len(core_files) - len(missing_files)
        }
        
        if missing_files:
            print(f"❌ Missing {len(missing_files)} core files: {missing_files}")
        else:
            print(f"✅ All {len(core_files)} core files present")
    
    def verify_documentation(self):
        """Verify all documentation files exist"""
        print("📚 Verifying documentation suite...")
        
        doc_files = [
            # Primary Documentation
            "README.md",
            "USER_GUIDE.md",
            "INSTALLATION_GUIDE.md",
            "CONTRIBUTING.md",
            
            # Technical Documentation
            "TECHNICAL_ARCHITECTURE_GUIDE.md",
            "API_DOCUMENTATION.md",
            "SYSTEM_CAPABILITIES_OVERVIEW.md",
            
            # Strategic Documentation
            "PARAGRAPH_PLATFORM_IMPLEMENTATION_PLAN.md",
            "PROJECT_MASTER_TIMELINE.md",
            "GRANULAR_MARKET_RESEARCH_ANALYSIS.md",
            "ZAO_EXECUTION_BLUEPRINT.md",
            
            # Implementation Guides
            "IMPLEMENTATION_SUMMARY.md",
            "ZAO_QUICK_START.md",
            "LAUNCH_DAY_SUMMARY.md",
            "FINAL_SYSTEM_DELIVERY.md",
            "COMPLETE_SYSTEM_OVERVIEW.md",
            
            # Content Examples
            "year_of_zao_launch_post.md"
        ]
        
        missing_docs = []
        for doc in doc_files:
            if not (self.project_root / doc).exists():
                missing_docs.append(doc)
        
        self.verification_results["checks"]["documentation"] = {
            "status": "pass" if not missing_docs else "fail",
            "total_docs": len(doc_files),
            "missing_docs": missing_docs,
            "found_docs": len(doc_files) - len(missing_docs)
        }
        
        if missing_docs:
            print(f"❌ Missing {len(missing_docs)} documentation files: {missing_docs}")
        else:
            print(f"✅ All {len(doc_files)} documentation files present")
    
    def verify_deployment_files(self):
        """Verify deployment configuration files"""
        print("🚀 Verifying deployment configuration...")
        
        deployment_files = [
            "requirements.txt",
            ".gitignore"
        ]
        
        missing_deploy = []
        for file in deployment_files:
            if not (self.project_root / file).exists():
                missing_deploy.append(file)
        
        # Check requirements.txt content
        req_content_valid = False
        if (self.project_root / "requirements.txt").exists():
            with open(self.project_root / "requirements.txt", 'r') as f:
                content = f.read()
                req_content_valid = "requests" in content and "pandas" in content
        
        self.verification_results["checks"]["deployment"] = {
            "status": "pass" if not missing_deploy and req_content_valid else "fail",
            "missing_files": missing_deploy,
            "requirements_valid": req_content_valid
        }
        
        if missing_deploy:
            print(f"❌ Missing deployment files: {missing_deploy}")
        elif not req_content_valid:
            print("❌ requirements.txt content invalid")
        else:
            print("✅ All deployment files configured correctly")
    
    def verify_database_integrity(self):
        """Verify database exists and has data"""
        print("🗄️ Verifying database integrity...")
        
        db_path = self.project_root / "paragraph_crm.db"
        
        if not db_path.exists():
            self.verification_results["checks"]["database"] = {
                "status": "fail",
                "error": "Database file not found"
            }
            print("❌ Database file not found")
            return
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Check if posts table exists and has data
            cursor.execute("SELECT COUNT(*) FROM posts")
            post_count = cursor.fetchone()[0]
            
            # Check if creators table exists and has data
            cursor.execute("SELECT COUNT(*) FROM creators")
            creator_count = cursor.fetchone()[0]
            
            conn.close()
            
            self.verification_results["checks"]["database"] = {
                "status": "pass" if post_count > 0 and creator_count > 0 else "warn",
                "post_count": post_count,
                "creator_count": creator_count
            }
            
            if post_count > 0 and creator_count > 0:
                print(f"✅ Database operational: {post_count} posts, {creator_count} creators")
            else:
                print(f"⚠️ Database exists but may need data: {post_count} posts, {creator_count} creators")
                
        except Exception as e:
            self.verification_results["checks"]["database"] = {
                "status": "fail",
                "error": str(e)
            }
            print(f"❌ Database error: {e}")
    
    def verify_system_functionality(self):
        """Test core system functionality"""
        print("⚙️ Verifying system functionality...")
        
        try:
            # Test imports
            sys.path.append(str(self.project_root))
            
            # Test core modules can be imported
            import paragraph_crm
            import arweave_fetcher
            
            self.verification_results["checks"]["functionality"] = {
                "status": "pass",
                "imports_successful": True
            }
            print("✅ Core system modules import successfully")
            
        except ImportError as e:
            self.verification_results["checks"]["functionality"] = {
                "status": "fail",
                "error": f"Import error: {e}"
            }
            print(f"❌ Import error: {e}")
        except Exception as e:
            self.verification_results["checks"]["functionality"] = {
                "status": "fail",
                "error": f"System error: {e}"
            }
            print(f"❌ System error: {e}")
    
    def verify_readme_links(self):
        """Verify README.md has proper documentation links"""
        print("🔗 Verifying README documentation links...")
        
        readme_path = self.project_root / "README.md"
        
        if not readme_path.exists():
            self.verification_results["checks"]["readme_links"] = {
                "status": "fail",
                "error": "README.md not found"
            }
            print("❌ README.md not found")
            return
        
        with open(readme_path, 'r', encoding='utf-8') as f:
            readme_content = f.read()
        
        # Check for key documentation links
        required_links = [
            "USER_GUIDE.md",
            "INSTALLATION_GUIDE.md",
            "TECHNICAL_ARCHITECTURE_GUIDE.md",
            "API_DOCUMENTATION.md",
            "CONTRIBUTING.md"
        ]
        
        missing_links = []
        for link in required_links:
            if link not in readme_content:
                missing_links.append(link)
        
        self.verification_results["checks"]["readme_links"] = {
            "status": "pass" if not missing_links else "fail",
            "missing_links": missing_links,
            "total_links_checked": len(required_links)
        }
        
        if missing_links:
            print(f"❌ README missing links to: {missing_links}")
        else:
            print("✅ README contains all required documentation links")
    
    def generate_deployment_report(self):
        """Generate comprehensive deployment report"""
        print("\n📊 Generating deployment report...")
        
        # Calculate overall status
        all_checks = self.verification_results["checks"]
        failed_checks = [name for name, check in all_checks.items() if check["status"] == "fail"]
        warning_checks = [name for name, check in all_checks.items() if check["status"] == "warn"]
        
        if failed_checks:
            self.verification_results["overall_status"] = "fail"
            status_emoji = "❌"
            status_text = "DEPLOYMENT BLOCKED"
        elif warning_checks:
            self.verification_results["overall_status"] = "warn"
            status_emoji = "⚠️"
            status_text = "DEPLOYMENT READY WITH WARNINGS"
        else:
            self.verification_results["overall_status"] = "pass"
            status_emoji = "✅"
            status_text = "DEPLOYMENT READY"
        
        print(f"\n{status_emoji} {status_text}")
        print("=" * 50)
        
        # Detailed results
        for check_name, check_result in all_checks.items():
            status = check_result["status"]
            emoji = "✅" if status == "pass" else "⚠️" if status == "warn" else "❌"
            print(f"{emoji} {check_name.replace('_', ' ').title()}: {status.upper()}")
            
            if "error" in check_result:
                print(f"   Error: {check_result['error']}")
            if "missing_files" in check_result and check_result["missing_files"]:
                print(f"   Missing: {check_result['missing_files']}")
        
        # Save report
        report_path = self.project_root / "deployment_verification_report.json"
        with open(report_path, 'w') as f:
            json.dump(self.verification_results, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: {report_path}")
        
        return self.verification_results["overall_status"]
    
    def run_full_verification(self):
        """Run complete deployment verification"""
        print("🚀 ZAO MUSIC INTELLIGENCE - DEPLOYMENT VERIFICATION")
        print("=" * 60)
        print(f"📅 Verification Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📁 Project Root: {self.project_root}")
        print()
        
        # Run all verification checks
        self.verify_core_files()
        self.verify_documentation()
        self.verify_deployment_files()
        self.verify_database_integrity()
        self.verify_system_functionality()
        self.verify_readme_links()
        
        # Generate final report
        overall_status = self.generate_deployment_report()
        
        if overall_status == "pass":
            print("\n🎵 READY FOR GITHUB DEPLOYMENT! 🎵")
            print("Run the following commands to deploy:")
            print("git add .")
            print('git commit -m "Complete ZAO Music Intelligence System - Production Ready"')
            print("git push origin main")
        elif overall_status == "warn":
            print("\n⚠️ DEPLOYMENT READY WITH WARNINGS")
            print("Review warnings above and deploy when ready")
        else:
            print("\n❌ DEPLOYMENT BLOCKED")
            print("Fix the issues above before deploying to GitHub")
        
        return overall_status

def main():
    """Main verification function"""
    verifier = DeploymentVerifier()
    return verifier.run_full_verification()

if __name__ == "__main__":
    exit_code = 0 if main() in ["pass", "warn"] else 1
    sys.exit(exit_code)
