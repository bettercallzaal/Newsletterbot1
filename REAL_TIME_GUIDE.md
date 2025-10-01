# Real-Time Paragraph Content System

🎉 **Your system now fetches LIVE posts from Paragraph.xyz via Arweave!**

## 🚀 Quick Start with Real Data

### 1. **Fetch Recent Posts (Last 24 Hours)**
```bash
# Get tech/music/art posts from last 24 hours
python main_app.py --categories tech music art --limit 10

# Search for specific topics in recent posts
python main_app.py --query "AI music" --hours-back 48

# Get posts from last 6 hours only
python main_app.py --hours-back 6 --limit 20
```

### 2. **Live Monitoring (Continuous)**
```bash
# Monitor for new posts every 10 minutes
python live_monitor.py --mode continuous

# Single check for new posts in last 2 hours
python live_monitor.py --mode single --hours-back 2

# View monitoring statistics
python live_monitor.py --mode stats
```

### 3. **Interactive Mode with Real Data**
```bash
python main_app.py --interactive
# Select option 1: Discover content (uses real Arweave data)
```

## 🔧 How It Works

### **Arweave Integration**
- **Data Source**: Posts are stored on Arweave (decentralized storage)
- **GraphQL API**: Queries Arweave for Paragraph posts using tags
- **Real-time**: Fetches posts from the last N hours
- **Fallback**: Uses mock data if no real posts found

### **Content Processing Pipeline**
1. **Query Arweave** → Find Paragraph posts by timestamp
2. **Fetch Content** → Download full post data from Arweave
3. **Extract Text** → Parse TipTap JSON and HTML content
4. **Categorize** → Classify as tech/music/art using keywords
5. **Filter** → Apply your search criteria and time filters
6. **Generate Responses** → Create personalized responses

## 📊 Command Options

### **Main App (`main_app.py`)**
```bash
python main_app.py [OPTIONS]

--categories, -c     Categories: tech, music, art (default: all)
--query, -q         Search query within posts
--limit, -l         Max number of results (default: 10)
--hours-back, -b    Hours back to search (default: 24)
--mock-data, -m     Use mock data instead of real Arweave data
--generate-all, -g  Generate responses for all found posts
--style-profile, -s Path to your style profile JSON
--interactive, -i   Interactive mode
```

### **Live Monitor (`live_monitor.py`)**
```bash
python live_monitor.py [OPTIONS]

--mode, -m          single, continuous, or stats
--hours-back, -h    Hours back for single check (default: 2)
--style-profile, -s Your style profile path
--config, -c        Monitor config file (default: monitor_config.json)
```

## ⚙️ Configuration

### **Monitor Configuration (`monitor_config.json`)**
```json
{
  "check_interval_minutes": 10,
  "categories": ["tech", "music", "art"],
  "auto_generate_responses": true,
  "max_posts_per_check": 20,
  "hours_back_initial": 2,
  "hours_back_regular": 0.5,
  "min_content_length": 100,
  "response_directory": "live_responses/",
  "log_file": "monitor.log"
}
```

## 🎯 Real-World Usage Examples

### **Daily Content Discovery**
```bash
# Morning routine: Check overnight posts
python main_app.py --hours-back 12 --categories tech music

# Lunch break: Quick check for new posts
python main_app.py --hours-back 4 --limit 5

# Evening: Generate responses to interesting posts
python main_app.py --hours-back 8 --generate-all
```

### **Focused Topic Monitoring**
```bash
# Monitor AI-related posts
python main_app.py --query "artificial intelligence" --hours-back 24

# Track music technology posts
python main_app.py --query "music production" --categories tech music

# Find Web3 art discussions
python main_app.py --query "NFT digital art" --categories art tech
```

### **Automated Response Generation**
```bash
# Set up continuous monitoring with auto-responses
python live_monitor.py --mode continuous --style-profile my_style.json

# This will:
# - Check every 10 minutes for new posts
# - Automatically generate responses
# - Save responses to live_responses/ directory
# - Log all activity to monitor.log
```

## 📁 File Structure After Running

```
paragraphblogs/
├── live_responses/           # Auto-generated responses
│   ├── response_ai_music_20250930_143022.md
│   ├── response_ai_music_20250930_143022_metadata.json
│   └── ...
├── processed_posts.json     # Tracks processed posts (avoid duplicates)
├── monitor_config.json      # Live monitoring configuration
├── monitor.log             # Activity log
└── your_style_profile.json # Your writing style profile
```

## 🔍 Troubleshooting

### **"No real posts found"**
- **Normal**: Arweave might not have posts matching your criteria in the timeframe
- **Solution**: Try longer time periods (`--hours-back 72`) or broader categories
- **Fallback**: System automatically uses mock data for testing

### **"Error fetching real data"**
- **Network**: Check internet connection
- **Arweave**: Service might be temporarily unavailable
- **Rate Limits**: Wait a few minutes between requests

### **"No posts matching categories"**
- **Keywords**: Posts might not contain your category keywords
- **Expand**: Try `--categories tech music art` (all categories)
- **Custom**: Edit keywords in `arweave_fetcher.py`

## 🎨 Customization

### **Add New Keywords**
Edit `arweave_fetcher.py`:
```python
self.tech_keywords.update({
    'blockchain', 'cryptocurrency', 'web3', 'defi'
})

self.music_keywords.update({
    'spotify', 'streaming', 'podcast', 'audio'
})
```

### **Modify Response Style**
Edit `enhanced_response_generator.py`:
```python
opening_styles=[
    "This piece on {topic} really resonates with my experience in {field}...",
    # Add your custom templates
]
```

## 🚨 Important Notes

### **Rate Limits**
- Arweave GraphQL has rate limits
- Live monitor includes delays between requests
- Don't run multiple monitors simultaneously

### **Data Freshness**
- Arweave posts might have a slight delay (few minutes)
- Some posts might not be immediately available
- System handles missing data gracefully

### **Storage**
- Responses are saved as markdown files
- Metadata is saved as JSON
- Processed posts list prevents duplicates

## 🎉 Success Indicators

✅ **System Working**: "Found X posts in last Y hours"  
✅ **Real Data**: "Successfully fetched X real posts from Arweave"  
✅ **Responses Generated**: "Response saved to: filename.md"  
✅ **Monitoring Active**: Regular log entries in monitor.log  

## 🔮 Next Steps

1. **Run Continuous Monitoring**: `python live_monitor.py --mode continuous`
2. **Set Up Style Profile**: Add your writing samples for better responses
3. **Customize Keywords**: Add topics you're most interested in
4. **Schedule**: Set up as a scheduled task/cron job for automation
5. **Integrate**: Connect with your publishing workflow (Twitter, blog, etc.)

---

**Your real-time Paragraph response system is now live! 🚀**
