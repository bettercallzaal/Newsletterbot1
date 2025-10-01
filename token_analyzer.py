#!/usr/bin/env python3
"""
Token Analyzer for Paragraph Posts
Analyzes tokens associated with creators and posts
"""

import requests
import json
import sqlite3
from typing import Dict, List, Optional
from dataclasses import dataclass
import time

@dataclass
class TokenData:
    """Token information structure"""
    address: str
    symbol: str
    name: str
    price_usd: float
    market_cap: float
    volume_24h: float
    holder_count: int
    creator_wallet: str
    associated_posts: List[str]
    launch_date: str
    dex_pairs: List[Dict]

class TokenAnalyzer:
    """Analyze tokens associated with Paragraph creators"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        self.dexscreener_api = "https://api.dexscreener.com/latest"
        self.coingecko_api = "https://api.coingecko.com/api/v3"
        
    def find_creator_tokens(self, creator_wallet: str) -> List[TokenData]:
        """Find tokens associated with a creator"""
        tokens = []
        
        # Search for tokens created by this wallet
        tokens.extend(self.search_tokens_by_creator(creator_wallet))
        
        # Search for tokens mentioned in their posts
        tokens.extend(self.search_tokens_in_posts(creator_wallet))
        
        return tokens
    
    def search_tokens_by_creator(self, wallet: str) -> List[TokenData]:
        """Search for tokens created by wallet address"""
        # This would query blockchain data for token deployments
        # Placeholder for actual implementation
        return []
    
    def search_tokens_in_posts(self, creator_wallet: str) -> List[TokenData]:
        """Find tokens mentioned in creator's posts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT transaction_id, content, title 
        FROM posts 
        WHERE author_wallet = ?
        """, (creator_wallet,))
        
        posts = cursor.fetchall()
        conn.close()
        
        tokens = []
        for post_id, content, title in posts:
            # Extract token symbols and addresses from content
            found_tokens = self.extract_tokens_from_text(content + " " + title)
            for token_info in found_tokens:
                token_data = self.get_token_data(token_info)
                if token_data:
                    token_data.associated_posts.append(post_id)
                    tokens.append(token_data)
        
        return tokens
    
    def extract_tokens_from_text(self, text: str) -> List[Dict]:
        """Extract token symbols and addresses from text"""
        import re
        
        tokens = []
        
        # Find token symbols (3-5 uppercase letters preceded by $)
        symbol_pattern = r'\$([A-Z]{3,5})\b'
        symbols = re.findall(symbol_pattern, text)
        
        # Find Ethereum addresses
        address_pattern = r'0x[a-fA-F0-9]{40}'
        addresses = re.findall(address_pattern, text)
        
        # Find common token mentions
        token_keywords = ['token', 'coin', 'crypto', '$', 'ticker']
        
        for symbol in symbols:
            tokens.append({'type': 'symbol', 'value': symbol})
        
        for address in addresses:
            tokens.append({'type': 'address', 'value': address})
        
        return tokens
    
    def get_token_data(self, token_info: Dict) -> Optional[TokenData]:
        """Get comprehensive token data from APIs"""
        if token_info['type'] == 'address':
            return self.get_token_by_address(token_info['value'])
        elif token_info['type'] == 'symbol':
            return self.get_token_by_symbol(token_info['value'])
        return None
    
    def get_token_by_address(self, address: str) -> Optional[TokenData]:
        """Get token data by contract address"""
        try:
            # Try DexScreener first
            response = requests.get(
                f"{self.dexscreener_api}/dex/tokens/{address}",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('pairs'):
                    pair = data['pairs'][0]  # Get first pair
                    
                    return TokenData(
                        address=address,
                        symbol=pair.get('baseToken', {}).get('symbol', ''),
                        name=pair.get('baseToken', {}).get('name', ''),
                        price_usd=float(pair.get('priceUsd', 0)),
                        market_cap=float(pair.get('marketCap', 0)),
                        volume_24h=float(pair.get('volume', {}).get('h24', 0)),
                        holder_count=0,  # Not available from DexScreener
                        creator_wallet='',
                        associated_posts=[],
                        launch_date=pair.get('pairCreatedAt', ''),
                        dex_pairs=[pair]
                    )
        except Exception as e:
            print(f"Error fetching token data for {address}: {e}")
        
        return None
    
    def get_token_by_symbol(self, symbol: str) -> Optional[TokenData]:
        """Get token data by symbol"""
        try:
            # Search CoinGecko for symbol
            response = requests.get(
                f"{self.coingecko_api}/search",
                params={'query': symbol},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                coins = data.get('coins', [])
                
                for coin in coins:
                    if coin.get('symbol', '').upper() == symbol.upper():
                        # Get detailed data
                        coin_id = coin['id']
                        detail_response = requests.get(
                            f"{self.coingecko_api}/coins/{coin_id}",
                            timeout=10
                        )
                        
                        if detail_response.status_code == 200:
                            coin_data = detail_response.json()
                            market_data = coin_data.get('market_data', {})
                            
                            return TokenData(
                                address=coin_data.get('contract_address', ''),
                                symbol=coin_data.get('symbol', '').upper(),
                                name=coin_data.get('name', ''),
                                price_usd=market_data.get('current_price', {}).get('usd', 0),
                                market_cap=market_data.get('market_cap', {}).get('usd', 0),
                                volume_24h=market_data.get('total_volume', {}).get('usd', 0),
                                holder_count=0,
                                creator_wallet='',
                                associated_posts=[],
                                launch_date=coin_data.get('genesis_date', ''),
                                dex_pairs=[]
                            )
                        break
        except Exception as e:
            print(f"Error fetching token data for {symbol}: {e}")
        
        return None
    
    def analyze_creator_portfolio(self, creator_wallet: str) -> Dict:
        """Analyze a creator's token portfolio and mentions"""
        tokens = self.find_creator_tokens(creator_wallet)
        
        total_market_cap = sum(token.market_cap for token in tokens if token.market_cap)
        total_volume = sum(token.volume_24h for token in tokens if token.volume_24h)
        
        # Get posts mentioning tokens
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT COUNT(*) FROM posts 
        WHERE author_wallet = ? AND (
            content LIKE '%token%' OR 
            content LIKE '%$%' OR 
            content LIKE '%crypto%'
        )
        """, (creator_wallet,))
        
        token_posts = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM posts WHERE author_wallet = ?", (creator_wallet,))
        total_posts = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'creator_wallet': creator_wallet,
            'tokens_found': len(tokens),
            'total_market_cap': total_market_cap,
            'total_volume_24h': total_volume,
            'token_posts': token_posts,
            'total_posts': total_posts,
            'token_mention_rate': token_posts / max(total_posts, 1),
            'tokens': [
                {
                    'symbol': token.symbol,
                    'name': token.name,
                    'price': token.price_usd,
                    'market_cap': token.market_cap,
                    'posts_mentioned': len(token.associated_posts)
                }
                for token in tokens
            ]
        }
    
    def save_token_data(self, token: TokenData):
        """Save token data to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT OR REPLACE INTO token_analytics VALUES (
            ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
        )
        ''', (
            token.address, token.symbol, token.price_usd,
            token.market_cap, token.volume_24h, token.holder_count,
            len(token.associated_posts)
        ))
        
        conn.commit()
        conn.close()
    
    def get_trending_tokens(self, days: int = 7) -> List[Dict]:
        """Get trending tokens mentioned in recent posts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
        SELECT content, title, author_handle, published_at
        FROM posts 
        WHERE published_at > datetime('now', '-{} days')
        AND (content LIKE '%$%' OR content LIKE '%token%')
        ORDER BY published_at DESC
        """.format(days))
        
        recent_posts = cursor.fetchall()
        conn.close()
        
        token_mentions = {}
        
        for content, title, author, date in recent_posts:
            tokens = self.extract_tokens_from_text(content + " " + title)
            
            for token_info in tokens:
                if token_info['type'] == 'symbol':
                    symbol = token_info['value']
                    if symbol not in token_mentions:
                        token_mentions[symbol] = {
                            'symbol': symbol,
                            'mentions': 0,
                            'authors': set(),
                            'latest_mention': date
                        }
                    
                    token_mentions[symbol]['mentions'] += 1
                    token_mentions[symbol]['authors'].add(author)
        
        # Convert to list and sort by mentions
        trending = []
        for symbol, data in token_mentions.items():
            trending.append({
                'symbol': symbol,
                'mentions': data['mentions'],
                'unique_authors': len(data['authors']),
                'latest_mention': data['latest_mention']
            })
        
        return sorted(trending, key=lambda x: x['mentions'], reverse=True)

def main():
    """Test token analyzer"""
    analyzer = TokenAnalyzer()
    
    print("🪙 Token Analyzer for Paragraph")
    print("=" * 40)
    
    # Get trending tokens
    trending = analyzer.get_trending_tokens(30)
    
    print("📈 Trending Tokens (Last 30 days):")
    for i, token in enumerate(trending[:10], 1):
        print(f"{i}. ${token['symbol']}")
        print(f"   Mentions: {token['mentions']}")
        print(f"   Authors: {token['unique_authors']}")
        print(f"   Latest: {token['latest_mention']}")
        print()

if __name__ == "__main__":
    main()
