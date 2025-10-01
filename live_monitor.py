#!/usr/bin/env python3
"""
Live Paragraph Monitor
Continuously monitors Paragraph for new posts and generates responses
"""

import time
import json
import os
from datetime import datetime, timedelta
from typing import Set, List
from dataclasses import asdict

from arweave_fetcher import ArweaveParagraphFetcher
from main_app import ParagraphResponseSystem
from paragraph_content_finder import ContentItem

class LiveParagraphMonitor:
    """Monitors Paragraph for new posts and generates responses"""
    
    def __init__(self, style_profile_path: str = None, config_file: str = "monitor_config.json"):
        self.fetcher = ArweaveParagraphFetcher()
        self.response_system = ParagraphResponseSystem(style_profile_path)
        self.config_file = config_file
        
        # Load configuration
        self.config = self.load_config()
        
        # Track processed posts to avoid duplicates
        self.processed_posts: Set[str] = set()
        self.load_processed_posts()
        
    def load_config(self) -> dict:
        """Load monitoring configuration"""
        default_config = {
            "check_interval_minutes": 10,
            "categories": ["tech", "music", "art"],
            "auto_generate_responses": True,
            "max_posts_per_check": 20,
            "hours_back_initial": 2,  # On startup, check last 2 hours
            "hours_back_regular": 0.5,  # Regular checks, last 30 minutes
            "min_content_length": 100,
            "response_directory": "live_responses/",
            "log_file": "monitor.log"
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    default_config.update(loaded_config)
            except Exception as e:
                print(f"⚠️ Error loading config: {e}, using defaults")
        
        return default_config
    
    def save_config(self):
        """Save current configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def load_processed_posts(self):
        """Load list of already processed posts"""
        processed_file = "processed_posts.json"
        if os.path.exists(processed_file):
            try:
                with open(processed_file, 'r') as f:
                    data = json.load(f)
                    self.processed_posts = set(data.get('processed_posts', []))
                    print(f"📚 Loaded {len(self.processed_posts)} previously processed posts")
            except Exception as e:
                print(f"⚠️ Error loading processed posts: {e}")
    
    def save_processed_posts(self):
        """Save list of processed posts"""
        processed_file = "processed_posts.json"
        data = {
            'processed_posts': list(self.processed_posts),
            'last_updated': datetime.now().isoformat()
        }
        with open(processed_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def log_message(self, message: str):
        """Log message with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        print(log_entry)
        
        # Also write to log file
        log_file = self.config.get('log_file', 'monitor.log')
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')
    
    def create_response_directory(self):
        """Create directory for responses if it doesn't exist"""
        response_dir = self.config.get('response_directory', 'live_responses/')
        if not os.path.exists(response_dir):
            os.makedirs(response_dir)
        return response_dir
    
    def check_for_new_posts(self, hours_back: float = None) -> List[ContentItem]:
        """Check for new posts since last check"""
        if hours_back is None:
            hours_back = self.config.get('hours_back_regular', 0.5)
        
        self.log_message(f"🔍 Checking for new posts in last {hours_back} hours...")
        
        try:
            # Fetch recent posts
            all_posts = self.fetcher.fetch_recent_posts(
                hours_back=int(hours_back * 60) if hours_back < 1 else int(hours_back),  # Convert to minutes if < 1 hour
                limit=self.config.get('max_posts_per_check', 20),
                categories=self.config.get('categories', ['tech', 'music', 'art'])
            )
            
            # Filter out already processed posts
            new_posts = []
            for post in all_posts:
                post_id = f"{post.author}_{post.title}"  # Simple ID based on author and title
                if post_id not in self.processed_posts:
                    # Check minimum content length
                    if len(post.excerpt) >= self.config.get('min_content_length', 100):
                        new_posts.append(post)
                        self.processed_posts.add(post_id)
            
            if new_posts:
                self.log_message(f"✅ Found {len(new_posts)} new posts")
            else:
                self.log_message("📭 No new posts found")
            
            return new_posts
            
        except Exception as e:
            self.log_message(f"❌ Error checking for posts: {e}")
            return []
    
    def process_new_post(self, post: ContentItem) -> bool:
        """Process a single new post"""
        try:
            self.log_message(f"📝 Processing: {post.title} by @{post.author}")
            
            # Generate response if auto-generation is enabled
            if self.config.get('auto_generate_responses', True):
                response_dir = self.create_response_directory()
                
                # Generate response
                response = self.response_system.generate_response_to_content(post, save_to_file=False)
                
                # Save response with timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_title = "".join(c for c in post.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
                safe_title = safe_title.replace(' ', '_').lower()[:50]
                
                filename = os.path.join(response_dir, f"response_{safe_title}_{timestamp}.md")
                
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(response)
                
                self.log_message(f"💾 Response saved: {filename}")
                
                # Also save post metadata
                metadata_file = filename.replace('.md', '_metadata.json')
                with open(metadata_file, 'w', encoding='utf-8') as f:
                    json.dump(asdict(post), f, indent=2, default=str)
            
            return True
            
        except Exception as e:
            self.log_message(f"❌ Error processing post: {e}")
            return False
    
    def run_single_check(self, hours_back: float = None):
        """Run a single check for new posts"""
        new_posts = self.check_for_new_posts(hours_back)
        
        if new_posts:
            self.log_message(f"🚀 Processing {len(new_posts)} new posts...")
            
            success_count = 0
            for post in new_posts:
                if self.process_new_post(post):
                    success_count += 1
            
            self.log_message(f"✅ Successfully processed {success_count}/{len(new_posts)} posts")
            
            # Save processed posts list
            self.save_processed_posts()
        
        return len(new_posts)
    
    def run_continuous_monitoring(self):
        """Run continuous monitoring"""
        self.log_message("🚀 Starting continuous Paragraph monitoring...")
        self.log_message(f"⚙️ Configuration:")
        self.log_message(f"   • Check interval: {self.config['check_interval_minutes']} minutes")
        self.log_message(f"   • Categories: {', '.join(self.config['categories'])}")
        self.log_message(f"   • Auto-generate responses: {self.config['auto_generate_responses']}")
        
        # Initial check with longer lookback
        self.log_message("🔄 Running initial check...")
        initial_hours = self.config.get('hours_back_initial', 2)
        self.run_single_check(initial_hours)
        
        # Continuous monitoring loop
        check_interval = self.config['check_interval_minutes'] * 60  # Convert to seconds
        
        try:
            while True:
                self.log_message(f"⏰ Waiting {self.config['check_interval_minutes']} minutes until next check...")
                time.sleep(check_interval)
                
                self.run_single_check()
                
        except KeyboardInterrupt:
            self.log_message("🛑 Monitoring stopped by user")
        except Exception as e:
            self.log_message(f"💥 Unexpected error: {e}")
            self.log_message("🔄 Restarting monitoring in 60 seconds...")
            time.sleep(60)
            self.run_continuous_monitoring()  # Restart
    
    def show_stats(self):
        """Show monitoring statistics"""
        print("📊 Monitoring Statistics")
        print("=" * 30)
        print(f"Processed posts: {len(self.processed_posts)}")
        
        # Check response directory
        response_dir = self.config.get('response_directory', 'live_responses/')
        if os.path.exists(response_dir):
            response_files = [f for f in os.listdir(response_dir) if f.endswith('.md')]
            print(f"Generated responses: {len(response_files)}")
        
        # Show recent activity from log
        log_file = self.config.get('log_file', 'monitor.log')
        if os.path.exists(log_file):
            print(f"\nRecent activity (from {log_file}):")
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[-10:]:  # Show last 10 log entries
                    print(f"  {line.strip()}")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Live Paragraph Monitor')
    parser.add_argument('--mode', '-m', choices=['single', 'continuous', 'stats'], 
                       default='single', help='Monitoring mode')
    parser.add_argument('--hours-back', '-h', type=float, default=2,
                       help='Hours back to check (for single mode)')
    parser.add_argument('--style-profile', '-s', type=str,
                       help='Path to style profile JSON file')
    parser.add_argument('--config', '-c', type=str, default='monitor_config.json',
                       help='Configuration file path')
    
    args = parser.parse_args()
    
    # Initialize monitor
    monitor = LiveParagraphMonitor(args.style_profile, args.config)
    
    if args.mode == 'single':
        print("🔍 Running single check...")
        count = monitor.run_single_check(args.hours_back)
        print(f"✅ Found and processed {count} new posts")
        
    elif args.mode == 'continuous':
        print("🔄 Starting continuous monitoring...")
        monitor.run_continuous_monitoring()
        
    elif args.mode == 'stats':
        monitor.show_stats()

if __name__ == "__main__":
    main()
