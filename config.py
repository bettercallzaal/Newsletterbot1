#!/usr/bin/env python3
"""
Configuration file for Paragraph Response System
Customize keywords, templates, and settings here
"""

# Content Discovery Keywords
TECH_KEYWORDS = {
    'ai', 'artificial intelligence', 'machine learning', 'blockchain', 'crypto', 
    'web3', 'nft', 'defi', 'programming', 'coding', 'software', 'development',
    'tech', 'technology', 'startup', 'innovation', 'digital', 'computer',
    'algorithm', 'data', 'cloud', 'cybersecurity', 'automation', 'api',
    'framework', 'javascript', 'python', 'react', 'nodejs', 'database'
}

MUSIC_KEYWORDS = {
    'music', 'song', 'album', 'artist', 'band', 'concert', 'performance',
    'instrument', 'guitar', 'piano', 'drums', 'vocals', 'melody', 'rhythm',
    'genre', 'hip hop', 'rock', 'jazz', 'classical', 'electronic', 'pop',
    'producer', 'studio', 'recording', 'audio', 'sound', 'beat', 'track',
    'streaming', 'spotify', 'soundcloud', 'bandcamp', 'vinyl', 'live music'
}

ART_KEYWORDS = {
    'art', 'artist', 'painting', 'sculpture', 'gallery', 'museum', 'creative',
    'design', 'visual', 'aesthetic', 'culture', 'exhibition', 'artwork',
    'photography', 'digital art', 'illustration', 'drawing', 'canvas',
    'contemporary', 'modern art', 'abstract', 'portrait', 'landscape',
    'installation', 'performance art', 'street art', 'graphic design'
}

# Response Templates
RESPONSE_TEMPLATES = {
    'openings': [
        "This piece on {topic} really resonates with me, especially {author}'s take on {aspect}.",
        "I've been thinking about {topic} lately, and {author}'s perspective here adds some fascinating layers.",
        "The way {author} explores {topic} connects to something I've been observing in {related_field}.",
        "There's a depth to {author}'s analysis of {topic} that goes beyond the surface-level discussions we usually see.",
        "Reading this made me reflect on my own relationship with {topic} and how it's evolved."
    ],
    
    'transitions': [
        "What really strikes me is",
        "The part that got me thinking was",
        "Here's what I find particularly compelling:",
        "This touches on something I've been wrestling with:",
        "What this really highlights for me is"
    ],
    
    'personal_insights': [
        "In my experience with {topic},",
        "I've noticed a similar pattern where",
        "From my perspective as someone who's worked in {field},",
        "What I've learned through my own journey with {topic} is that",
        "My take, having spent time in both {field1} and {field2}, is that"
    ],
    
    'conclusions': [
        "Ultimately, what {author} is pointing toward is",
        "This brings us back to a fundamental question about",
        "The real opportunity I see here is",
        "What excites me most about this direction is",
        "Looking ahead, I think the key insight is"
    ],
    
    'calls_to_action': [
        "I'm curious - what's your experience been with {topic}?",
        "Would love to hear from others who've navigated {topic} differently.",
        "What questions does this raise for you about {field}?",
        "Anyone else seeing similar patterns in {topic}?",
        "How do you think {topic} will evolve from here?"
    ]
}

# Writing Style Preferences
STYLE_PREFERENCES = {
    'sentence_length': 'medium',  # short, medium, long
    'tone': 'thoughtful',  # casual, thoughtful, analytical, passionate
    'structure': 'clear_sections',  # flowing, clear_sections, bullet_points
    'personal_voice': True,  # Include personal experiences and insights
    'questions': True,  # End with discussion questions
    'examples': True,  # Include concrete examples
}

# Content Discovery Settings
DISCOVERY_SETTINGS = {
    'default_categories': ['tech', 'music', 'art'],
    'default_limit': 10,
    'min_content_length': 100,  # Minimum excerpt length
    'relevance_threshold': 0.3,  # Minimum relevance score
}

# File Output Settings
OUTPUT_SETTINGS = {
    'response_format': 'markdown',  # markdown, html, txt
    'include_metadata': True,  # Include source info in responses
    'save_responses': True,  # Auto-save generated responses
    'response_directory': 'responses/',  # Directory for saved responses
}

# API Settings (for future Paragraph.xyz integration)
API_SETTINGS = {
    'base_url': 'https://paragraph.com',
    'rate_limit': 10,  # Requests per minute
    'timeout': 30,  # Request timeout in seconds
    'user_agent': 'ParagraphResponseBot/1.0',
}

# Advanced Style Analysis Settings
STYLE_ANALYSIS = {
    'min_sample_length': 200,  # Minimum words for style analysis
    'vocabulary_complexity_weight': 0.3,
    'sentence_pattern_weight': 0.4,
    'tone_analysis_weight': 0.3,
    'common_phrases_threshold': 2,  # Minimum occurrences for phrase detection
}
