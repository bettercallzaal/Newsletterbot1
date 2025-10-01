# Paragraph CRM & Analytics System

A comprehensive Customer Relationship Management and analytics system for Paragraph.xyz that tracks posts, creators, tokens, remixes, and monetization patterns since the remix feature launch.

## 🎯 What This System Does

### **Complete Post Cache**
- Fetches ALL posts from Paragraph since remix feature launch
- Stores comprehensive metadata (content, author, publication, timestamps)
- Tracks monetization features (paywalls, tips, token-gating)
- Analyzes content patterns and engagement metrics

### **Token Ecosystem Analysis**
- Identifies tokens mentioned in posts
- Tracks creator token portfolios
- Analyzes token trends and market data
- Maps token-creator relationships

### **Remix & Viral Tracking**
- Detects remix relationships between posts
- Calculates viral scores and influence networks
- Tracks content genealogy and evolution
- Identifies top influencers and trending content

### **Creator CRM**
- Comprehensive creator profiles and metrics
- Monetization scoring and analysis
- Publishing patterns and engagement rates
- Token activity and portfolio tracking

## 🚀 Quick Start

### **1. Install Dependencies**
```bash
pip install -r requirements_crm.txt
```

### **2. Run Full Analysis**
```bash
# Complete analysis from remix launch date
python run_full_crm.py --remix-launch-date 2023-01-01

# Export top 50 creator profiles
python run_full_crm.py --export-creators 50
```

### **3. View Results**
```bash
# Dashboard analytics
python crm_dashboard.py

# Token analysis
python token_analyzer.py

# Remix patterns
python remix_tracker.py
```

## 📊 System Components

### **Core CRM (`paragraph_crm.py`)**
- Historical post collection from Arweave
- Content analysis and categorization
- Monetization feature detection
- Creator metrics tracking

### **Token Analyzer (`token_analyzer.py`)**
- Token mention extraction from posts
- Market data integration (DexScreener, CoinGecko)
- Creator portfolio analysis
- Trending token identification

### **Remix Tracker (`remix_tracker.py`)**
- Remix relationship detection
- Viral content scoring
- Influence network mapping
- Content genealogy tracking

### **CRM Dashboard (`crm_dashboard.py`)**
- Platform-wide analytics
- Creator performance reports
- Token ecosystem insights
- Actionable recommendations

## 🗄️ Database Schema

### **Posts Table**
```sql
- transaction_id (PRIMARY KEY)
- title, content, excerpt
- author_wallet, author_handle
- publication_slug, category, tags
- published_at, word_count, reading_time
- monetization flags (paywall, tips, token-gated)
- engagement metrics (views, likes, comments)
- creator metrics (follower_count, earnings)
```

### **Creators Table**
```sql
- wallet_address (PRIMARY KEY)
- handle, display_name, bio
- follower_count, post_count, earnings
- token_address, verification status
- engagement rates, top categories
```

### **Token Analytics Table**
```sql
- token_address, symbol, price, market_cap
- volume_24h, holder_count
- associated_posts, timestamp
```

### **Remix Relationships**
```sql
- original_post_id, remix_post_id
- authors, remix_type, similarity_score
- engagement_boost, viral_metrics
```

## 📈 Analytics Features

### **Platform Metrics**
- Total posts, creators, publications
- Growth trends and publishing patterns
- Content distribution by category
- Monetization adoption rates

### **Creator Analytics**
- Post frequency and consistency
- Engagement rates and audience growth
- Monetization effectiveness scoring
- Token activity and portfolio value

### **Token Ecosystem**
- Trending tokens by mention frequency
- Creator-token relationship mapping
- Market data integration and tracking
- Token community analysis

### **Viral Content Analysis**
- Remix pattern detection and scoring
- Influence network visualization
- Content genealogy tracking
- Viral coefficient calculations

## 🎯 Use Cases

### **For Platform Operators**
- Track platform growth and engagement
- Identify top creators and content
- Monitor monetization feature adoption
- Detect trending topics and tokens

### **For Creators**
- Analyze your performance metrics
- Track your influence and reach
- Monitor token mentions and portfolio
- Identify collaboration opportunities

### **For Investors/Researchers**
- Map the creator economy landscape
- Track token ecosystem development
- Analyze viral content patterns
- Identify emerging trends and opportunities

### **For Developers**
- Access comprehensive Paragraph data
- Build apps on top of the CRM system
- Integrate with token and DeFi protocols
- Create custom analytics and tools

## 🔧 Configuration

### **Remix Launch Date**
Set when remix features became available:
```bash
python run_full_crm.py --remix-launch-date 2023-06-01
```

### **API Integration**
The system integrates with:
- **Arweave GraphQL**: Post data retrieval
- **DexScreener API**: Token market data
- **CoinGecko API**: Token information
- **Custom APIs**: Creator metrics (when available)

### **Database Customization**
```bash
# Use custom database location
python run_full_crm.py --db-path /path/to/custom.db
```

## 📊 Sample Outputs

### **Platform Overview**
```
📈 Platform Stats:
  Total Posts: 15,847
  Unique Creators: 2,341
  Publications: 892
  Avg Word Count: 847
  Monetized Posts: 1,205
```

### **Token Ecosystem**
```
🪙 Trending Tokens (Last 30 days):
1. $DEGEN - 156 mentions by 43 creators
2. $HIGHER - 89 mentions by 28 creators
3. $BUILD - 67 mentions by 31 creators
```

### **Viral Content**
```
🔥 Top Viral Posts:
1. "The Future of Creator Tokens" - Score: 187.3
2. "Why I'm Building in Public" - Score: 142.8
3. "NFTs Beyond Art" - Score: 128.4
```

### **Creator Insights**
```
👑 Top Influencers:
1. @creator1 - Influence Score: 245.7
2. @creator2 - Influence Score: 198.3
3. @creator3 - Influence Score: 176.9
```

## 🔮 Advanced Features

### **Predictive Analytics**
- Creator growth trajectory prediction
- Token trend forecasting
- Viral content probability scoring
- Monetization optimization suggestions

### **Network Analysis**
- Creator collaboration networks
- Token community mapping
- Influence propagation patterns
- Cross-platform activity correlation

### **Content Intelligence**
- Topic modeling and trend detection
- Sentiment analysis and scoring
- Content quality assessment
- Engagement prediction models

## 🚨 Important Notes

### **Rate Limits**
- Arweave: Respects GraphQL rate limits
- Token APIs: Built-in delays and retry logic
- Batch processing: Configurable batch sizes

### **Data Privacy**
- Only processes public Paragraph data
- Wallet addresses are hashed for privacy
- No personal information stored
- Complies with decentralized data principles

### **Performance**
- SQLite for fast local analysis
- Efficient indexing for large datasets
- Incremental updates and caching
- Parallel processing where possible

## 🤝 Contributing

The system is designed to be extensible:

1. **Add New Metrics**: Extend database schema
2. **New APIs**: Add integration modules
3. **Custom Analytics**: Build on existing data
4. **Visualization**: Create new dashboard components

## 📄 License

Open source - adapt for your Paragraph analytics needs!

---

**Your comprehensive Paragraph CRM system is ready! 🚀**

Start with: `python run_full_crm.py`
