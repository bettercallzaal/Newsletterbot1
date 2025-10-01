#!/usr/bin/env python3
"""
Writing Style Analyzer for @thezao
Analyzes writing patterns and generates style profiles
"""

import re
import json
from typing import Dict, List, Tuple
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
import statistics

@dataclass
class StyleProfile:
    """Represents a writing style profile"""
    avg_sentence_length: float
    avg_paragraph_length: float
    vocabulary_complexity: float
    common_phrases: List[str]
    tone_indicators: Dict[str, int]
    structural_patterns: Dict[str, int]
    preferred_topics: List[str]
    writing_voice: str

class WritingStyleAnalyzer:
    """Analyze writing style from text samples"""
    
    def __init__(self):
        self.tone_words = {
            'analytical': ['analyze', 'examine', 'consider', 'evaluate', 'assess', 'study'],
            'thoughtful': ['reflect', 'ponder', 'contemplate', 'think', 'wonder', 'muse'],
            'passionate': ['love', 'hate', 'amazing', 'incredible', 'fantastic', 'terrible'],
            'technical': ['implement', 'algorithm', 'framework', 'architecture', 'system'],
            'creative': ['imagine', 'create', 'design', 'artistic', 'innovative', 'original'],
            'conversational': ['you know', 'i think', 'personally', 'honestly', 'basically']
        }
        
        self.structural_markers = {
            'lists': r'^\s*[-*•]\s+',
            'numbered_lists': r'^\s*\d+\.\s+',
            'headers': r'^#+\s+',
            'questions': r'\?$',
            'exclamations': r'!$',
            'quotes': r'"[^"]*"',
            'code_blocks': r'```[\s\S]*?```',
            'emphasis': r'\*[^*]+\*|_[^_]+_'
        }
    
    def analyze_text_structure(self, text: str) -> Dict:
        """Analyze structural elements of the text"""
        lines = text.split('\n')
        
        structure = {
            'total_lines': len(lines),
            'paragraphs': len([line for line in lines if line.strip()]),
            'empty_lines': len([line for line in lines if not line.strip()]),
        }
        
        # Count structural elements
        for element, pattern in self.structural_markers.items():
            matches = re.findall(pattern, text, re.MULTILINE)
            structure[element] = len(matches)
        
        return structure
    
    def analyze_sentence_patterns(self, text: str) -> Dict:
        """Analyze sentence-level patterns"""
        # Split into sentences (basic approach)
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return {'avg_length': 0, 'length_variance': 0, 'total_sentences': 0}
        
        lengths = [len(s.split()) for s in sentences]
        
        return {
            'total_sentences': len(sentences),
            'avg_length': statistics.mean(lengths),
            'length_variance': statistics.variance(lengths) if len(lengths) > 1 else 0,
            'shortest': min(lengths),
            'longest': max(lengths)
        }
    
    def analyze_vocabulary(self, text: str) -> Dict:
        """Analyze vocabulary complexity and patterns"""
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        if not words:
            return {'total_words': 0, 'unique_words': 0, 'complexity': 0}
        
        word_counts = Counter(words)
        unique_words = len(word_counts)
        total_words = len(words)
        
        # Simple complexity measure: ratio of unique to total words
        complexity = unique_words / total_words if total_words > 0 else 0
        
        # Find common words (excluding very common ones)
        common_stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'}
        
        meaningful_words = {word: count for word, count in word_counts.items() 
                          if word not in common_stopwords and len(word) > 3}
        
        return {
            'total_words': total_words,
            'unique_words': unique_words,
            'complexity': complexity,
            'most_common': dict(Counter(meaningful_words).most_common(10))
        }
    
    def analyze_tone(self, text: str) -> Dict[str, int]:
        """Analyze tone indicators in the text"""
        text_lower = text.lower()
        tone_scores = {}
        
        for tone, words in self.tone_words.items():
            score = sum(text_lower.count(word) for word in words)
            tone_scores[tone] = score
        
        return tone_scores
    
    def extract_common_phrases(self, text: str, min_length: int = 2, max_length: int = 4) -> List[str]:
        """Extract common phrases from the text"""
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        phrases = []
        
        for length in range(min_length, max_length + 1):
            for i in range(len(words) - length + 1):
                phrase = ' '.join(words[i:i + length])
                phrases.append(phrase)
        
        phrase_counts = Counter(phrases)
        # Return phrases that appear more than once
        return [phrase for phrase, count in phrase_counts.items() if count > 1]
    
    def create_style_profile(self, texts: List[str]) -> StyleProfile:
        """Create a comprehensive style profile from multiple texts"""
        if not texts:
            return StyleProfile(0, 0, 0, [], {}, {}, [], "unknown")
        
        combined_text = '\n\n'.join(texts)
        
        # Analyze different aspects
        sentence_analysis = self.analyze_sentence_patterns(combined_text)
        vocab_analysis = self.analyze_vocabulary(combined_text)
        tone_analysis = self.analyze_tone(combined_text)
        structure_analysis = self.analyze_text_structure(combined_text)
        common_phrases = self.extract_common_phrases(combined_text)
        
        # Determine writing voice based on tone analysis
        dominant_tone = max(tone_analysis.items(), key=lambda x: x[1])[0] if tone_analysis else "neutral"
        
        # Extract preferred topics (simplified - would use more sophisticated NLP in practice)
        topic_keywords = {
            'technology': ['tech', 'software', 'code', 'programming', 'digital', 'ai', 'algorithm'],
            'music': ['music', 'song', 'artist', 'album', 'sound', 'audio', 'instrument'],
            'art': ['art', 'design', 'creative', 'visual', 'aesthetic', 'culture'],
            'business': ['business', 'market', 'strategy', 'growth', 'revenue', 'company'],
            'philosophy': ['philosophy', 'think', 'meaning', 'purpose', 'existence', 'truth']
        }
        
        topic_scores = {}
        text_lower = combined_text.lower()
        for topic, keywords in topic_keywords.items():
            score = sum(text_lower.count(keyword) for keyword in keywords)
            topic_scores[topic] = score
        
        preferred_topics = [topic for topic, score in sorted(topic_scores.items(), key=lambda x: x[1], reverse=True)[:3] if score > 0]
        
        return StyleProfile(
            avg_sentence_length=sentence_analysis.get('avg_length', 0),
            avg_paragraph_length=structure_analysis.get('paragraphs', 0) / max(structure_analysis.get('total_lines', 1), 1),
            vocabulary_complexity=vocab_analysis.get('complexity', 0),
            common_phrases=common_phrases[:10],  # Top 10 common phrases
            tone_indicators=tone_analysis,
            structural_patterns=structure_analysis,
            preferred_topics=preferred_topics,
            writing_voice=dominant_tone
        )
    
    def save_style_profile(self, profile: StyleProfile, filename: str):
        """Save style profile to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(asdict(profile), f, indent=2, ensure_ascii=False)
    
    def load_style_profile(self, filename: str) -> StyleProfile:
        """Load style profile from JSON file"""
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return StyleProfile(**data)

def main():
    """Example usage of the style analyzer"""
    analyzer = WritingStyleAnalyzer()
    
    # Sample texts (in a real scenario, these would be @thezao's actual writings)
    sample_texts = [
        """
        The intersection of technology and creativity has always fascinated me. When I look at how AI is transforming music production, I see both incredible opportunities and genuine concerns that deserve our attention.
        
        Consider how machine learning algorithms can now generate melodies, harmonies, and even full compositions. This isn't just about automation - it's about augmenting human creativity in ways we've never seen before.
        
        But here's what I find most interesting: the best AI-generated music still requires human curation, emotional intelligence, and artistic vision. The technology amplifies our capabilities rather than replacing them.
        """,
        
        """
        I've been thinking about the role of authenticity in digital art lately. With NFTs and blockchain technology, we have new ways to verify and monetize creative work, but we also face questions about what makes art valuable.
        
        The technical infrastructure is fascinating - immutable records, smart contracts, decentralized ownership. Yet the real value lies in the human stories, emotions, and experiences that art represents.
        
        What excites me most is how these tools can empower artists to connect directly with their audience, bypassing traditional gatekeepers while maintaining creative control.
        """
    ]
    
    print("🔍 Analyzing writing style...")
    profile = analyzer.create_style_profile(sample_texts)
    
    print("\n📊 Style Profile Results:")
    print(f"Average sentence length: {profile.avg_sentence_length:.1f} words")
    print(f"Vocabulary complexity: {profile.vocabulary_complexity:.2f}")
    print(f"Writing voice: {profile.writing_voice}")
    print(f"Preferred topics: {', '.join(profile.preferred_topics)}")
    print(f"Top tone indicators: {dict(sorted(profile.tone_indicators.items(), key=lambda x: x[1], reverse=True)[:3])}")
    
    # Save profile
    analyzer.save_style_profile(profile, 'thezao_style_profile.json')
    print("\n💾 Style profile saved to 'thezao_style_profile.json'")

if __name__ == "__main__":
    main()
