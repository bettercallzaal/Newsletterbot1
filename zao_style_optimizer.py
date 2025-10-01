#!/usr/bin/env python3
"""
ZAO Style Optimizer
Advanced writing style analysis and improvement system for ZAO newsletter/blog content
"""

import sqlite3
import json
import re
from datetime import datetime
from typing import Dict, List, Tuple
import pandas as pd
from dataclasses import dataclass
from collections import Counter
import nltk
from textblob import TextBlob

@dataclass
class StyleMetric:
    """Style analysis metric"""
    metric_name: str
    current_score: float
    target_score: float
    improvement_suggestions: List[str]
    examples: List[str]

class ZAOStyleOptimizer:
    """Advanced style optimization for ZAO content"""
    
    def __init__(self, db_path: str = "paragraph_crm.db"):
        self.db_path = db_path
        
        # ZAO brand voice characteristics
        self.zao_voice_profile = {
            'tone': 'analytical_contrarian',
            'expertise_level': 'advanced',
            'personality': ['insightful', 'data-driven', 'provocative', 'authentic'],
            'target_audience': 'web3_builders_investors',
            'content_pillars': ['market_intelligence', 'builder_spotlights', 'contrarian_analysis']
        }
        
        # Style benchmarks from successful creators
        self.style_benchmarks = self.load_style_benchmarks()
    
    def load_style_benchmarks(self) -> Dict:
        """Load style benchmarks from high-performing Paragraph creators"""
        
        conn = sqlite3.connect(self.db_path)
        
        # Get successful posts (high word count, monetized, etc.)
        successful_posts = pd.read_sql_query("""
        SELECT title, content, author_handle, word_count, has_paywall
        FROM posts 
        WHERE word_count > 200 OR has_paywall = 1
        ORDER BY word_count DESC
        LIMIT 20
        """, conn)
        
        conn.close()
        
        if len(successful_posts) == 0:
            return self.get_default_benchmarks()
        
        # Analyze successful content patterns
        benchmarks = {
            'avg_sentence_length': self.calculate_avg_sentence_length(successful_posts),
            'vocabulary_complexity': self.calculate_vocabulary_complexity(successful_posts),
            'engagement_patterns': self.analyze_engagement_patterns(successful_posts),
            'structure_patterns': self.analyze_structure_patterns(successful_posts),
            'tone_patterns': self.analyze_tone_patterns(successful_posts)
        }
        
        return benchmarks
    
    def get_default_benchmarks(self) -> Dict:
        """Default style benchmarks for Web3 content"""
        
        return {
            'avg_sentence_length': 18.5,  # Words per sentence
            'vocabulary_complexity': 0.65,  # Complexity score
            'engagement_patterns': {
                'questions_per_100_words': 2.5,
                'lists_per_post': 1.8,
                'examples_per_post': 2.2
            },
            'structure_patterns': {
                'paragraphs_per_post': 8.5,
                'words_per_paragraph': 45,
                'subheadings_per_post': 3.2
            },
            'tone_patterns': {
                'analytical_words': 15,  # Per 100 words
                'action_words': 8,
                'technical_terms': 12
            }
        }
    
    def calculate_avg_sentence_length(self, posts: pd.DataFrame) -> float:
        """Calculate average sentence length from successful posts"""
        
        total_words = 0
        total_sentences = 0
        
        for _, post in posts.iterrows():
            content = post['content'] or ""
            sentences = content.split('.')
            words = content.split()
            
            total_sentences += len(sentences)
            total_words += len(words)
        
        return total_words / max(total_sentences, 1)
    
    def calculate_vocabulary_complexity(self, posts: pd.DataFrame) -> float:
        """Calculate vocabulary complexity score"""
        
        all_words = []
        
        for _, post in posts.iterrows():
            content = post['content'] or ""
            words = re.findall(r'\b\w+\b', content.lower())
            all_words.extend(words)
        
        if not all_words:
            return 0.5
        
        # Complexity based on unique words ratio and average word length
        unique_ratio = len(set(all_words)) / len(all_words)
        avg_word_length = sum(len(word) for word in all_words) / len(all_words)
        
        complexity = (unique_ratio * 0.6) + ((avg_word_length - 4) / 10 * 0.4)
        
        return min(max(complexity, 0), 1)
    
    def analyze_engagement_patterns(self, posts: pd.DataFrame) -> Dict:
        """Analyze engagement-driving patterns"""
        
        patterns = {
            'questions_per_100_words': 0,
            'lists_per_post': 0,
            'examples_per_post': 0
        }
        
        total_posts = len(posts)
        total_words = 0
        
        for _, post in posts.iterrows():
            content = post['content'] or ""
            words = len(content.split())
            total_words += words
            
            # Count questions
            questions = content.count('?')
            patterns['questions_per_100_words'] += questions
            
            # Count lists (numbered or bulleted)
            lists = len(re.findall(r'(\d+\.|•|\-\s)', content))
            patterns['lists_per_post'] += lists
            
            # Count examples ("for example", "such as", etc.)
            examples = len(re.findall(r'(for example|such as|e\.g\.|like|including)', content.lower()))
            patterns['examples_per_post'] += examples
        
        # Normalize
        if total_posts > 0:
            patterns['questions_per_100_words'] = (patterns['questions_per_100_words'] / total_words) * 100
            patterns['lists_per_post'] /= total_posts
            patterns['examples_per_post'] /= total_posts
        
        return patterns
    
    def analyze_structure_patterns(self, posts: pd.DataFrame) -> Dict:
        """Analyze content structure patterns"""
        
        patterns = {
            'paragraphs_per_post': 0,
            'words_per_paragraph': 0,
            'subheadings_per_post': 0
        }
        
        total_posts = len(posts)
        total_paragraphs = 0
        total_words = 0
        
        for _, post in posts.iterrows():
            content = post['content'] or ""
            
            # Count paragraphs (double line breaks)
            paragraphs = content.split('\n\n')
            paragraphs = [p.strip() for p in paragraphs if p.strip()]
            
            patterns['paragraphs_per_post'] += len(paragraphs)
            total_paragraphs += len(paragraphs)
            
            words = len(content.split())
            total_words += words
            
            # Count subheadings (lines with # or all caps)
            subheadings = len(re.findall(r'(^#{1,3}\s|^[A-Z\s]{5,}$)', content, re.MULTILINE))
            patterns['subheadings_per_post'] += subheadings
        
        # Normalize
        if total_posts > 0:
            patterns['paragraphs_per_post'] /= total_posts
            patterns['subheadings_per_post'] /= total_posts
        
        if total_paragraphs > 0:
            patterns['words_per_paragraph'] = total_words / total_paragraphs
        
        return patterns
    
    def analyze_tone_patterns(self, posts: pd.DataFrame) -> Dict:
        """Analyze tone and voice patterns"""
        
        patterns = {
            'analytical_words': 0,
            'action_words': 0,
            'technical_terms': 0
        }
        
        # Word lists for different tones
        analytical_words = ['analyze', 'examine', 'consider', 'evaluate', 'assess', 'review', 'study', 'investigate']
        action_words = ['build', 'create', 'develop', 'implement', 'execute', 'launch', 'deploy', 'optimize']
        technical_terms = ['protocol', 'algorithm', 'blockchain', 'smart contract', 'api', 'framework', 'architecture']
        
        total_words = 0
        
        for _, post in posts.iterrows():
            content = (post['content'] or "").lower()
            words = content.split()
            total_words += len(words)
            
            # Count word types
            patterns['analytical_words'] += sum(1 for word in analytical_words if word in content)
            patterns['action_words'] += sum(1 for word in action_words if word in content)
            patterns['technical_terms'] += sum(1 for word in technical_terms if word in content)
        
        # Normalize per 100 words
        if total_words > 0:
            for key in patterns:
                patterns[key] = (patterns[key] / total_words) * 100
        
        return patterns
    
    def analyze_zao_content_style(self, content: str, title: str = "") -> Dict:
        """Analyze ZAO content against style benchmarks"""
        
        analysis = {
            'content_metrics': self.calculate_content_metrics(content, title),
            'style_scores': self.calculate_style_scores(content),
            'zao_alignment': self.assess_zao_alignment(content, title),
            'improvement_areas': []
        }
        
        # Compare against benchmarks
        benchmarks = self.style_benchmarks
        
        # Sentence length analysis
        current_sentence_length = analysis['content_metrics']['avg_sentence_length']
        target_sentence_length = benchmarks['avg_sentence_length']
        
        if abs(current_sentence_length - target_sentence_length) > 3:
            analysis['improvement_areas'].append({
                'area': 'sentence_length',
                'current': current_sentence_length,
                'target': target_sentence_length,
                'suggestion': self.get_sentence_length_suggestion(current_sentence_length, target_sentence_length)
            })
        
        # Vocabulary complexity
        current_complexity = analysis['style_scores']['vocabulary_complexity']
        target_complexity = benchmarks['vocabulary_complexity']
        
        if abs(current_complexity - target_complexity) > 0.1:
            analysis['improvement_areas'].append({
                'area': 'vocabulary_complexity',
                'current': current_complexity,
                'target': target_complexity,
                'suggestion': self.get_vocabulary_suggestion(current_complexity, target_complexity)
            })
        
        # Engagement patterns
        engagement_gaps = self.identify_engagement_gaps(content, benchmarks['engagement_patterns'])
        analysis['improvement_areas'].extend(engagement_gaps)
        
        return analysis
    
    def calculate_content_metrics(self, content: str, title: str = "") -> Dict:
        """Calculate basic content metrics"""
        
        words = content.split()
        sentences = [s.strip() for s in content.split('.') if s.strip()]
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        return {
            'word_count': len(words),
            'sentence_count': len(sentences),
            'paragraph_count': len(paragraphs),
            'avg_sentence_length': len(words) / max(len(sentences), 1),
            'avg_paragraph_length': len(words) / max(len(paragraphs), 1),
            'title_length': len(title.split()) if title else 0,
            'reading_time_minutes': max(1, len(words) // 200)
        }
    
    def calculate_style_scores(self, content: str) -> Dict:
        """Calculate style quality scores"""
        
        words = content.split()
        unique_words = set(word.lower() for word in words)
        
        # Vocabulary complexity
        vocab_complexity = len(unique_words) / max(len(words), 1)
        
        # Readability (simplified)
        avg_word_length = sum(len(word) for word in words) / max(len(words), 1)
        readability = max(0, 1 - (avg_word_length - 5) / 10)
        
        # Engagement indicators
        questions = content.count('?')
        exclamations = content.count('!')
        engagement_score = min(1, (questions + exclamations) / max(len(words) / 50, 1))
        
        return {
            'vocabulary_complexity': vocab_complexity,
            'readability_score': readability,
            'engagement_score': engagement_score,
            'technical_density': self.calculate_technical_density(content)
        }
    
    def calculate_technical_density(self, content: str) -> float:
        """Calculate technical content density"""
        
        technical_terms = [
            'blockchain', 'cryptocurrency', 'smart contract', 'defi', 'nft', 'dao', 'web3',
            'protocol', 'algorithm', 'api', 'framework', 'token', 'wallet', 'mining',
            'consensus', 'decentralized', 'ethereum', 'bitcoin', 'layer', 'network'
        ]
        
        content_lower = content.lower()
        technical_count = sum(1 for term in technical_terms if term in content_lower)
        word_count = len(content.split())
        
        return technical_count / max(word_count / 100, 1)  # Technical terms per 100 words
    
    def assess_zao_alignment(self, content: str, title: str = "") -> Dict:
        """Assess alignment with ZAO brand voice"""
        
        content_lower = content.lower()
        title_lower = title.lower()
        
        # ZAO voice indicators
        analytical_indicators = ['analysis', 'data', 'insight', 'trend', 'pattern', 'examine']
        contrarian_indicators = ['however', 'contrary', 'different', 'alternative', 'overlooked']
        authority_indicators = ['experience', 'research', 'study', 'evidence', 'proven']
        
        scores = {
            'analytical_voice': sum(1 for word in analytical_indicators if word in content_lower),
            'contrarian_voice': sum(1 for word in contrarian_indicators if word in content_lower),
            'authority_voice': sum(1 for word in authority_indicators if word in content_lower),
            'web3_relevance': self.calculate_technical_density(content)
        }
        
        # Overall ZAO alignment score
        total_words = len(content.split())
        alignment_score = sum(scores.values()) / max(total_words / 100, 1)
        
        return {
            'alignment_score': min(alignment_score, 1),
            'voice_breakdown': scores,
            'zao_strengths': self.identify_zao_strengths(content),
            'zao_gaps': self.identify_zao_gaps(content)
        }
    
    def identify_zao_strengths(self, content: str) -> List[str]:
        """Identify ZAO voice strengths in content"""
        
        strengths = []
        content_lower = content.lower()
        
        if 'data' in content_lower or 'analysis' in content_lower:
            strengths.append("Strong analytical approach")
        
        if any(word in content_lower for word in ['however', 'but', 'contrary']):
            strengths.append("Contrarian perspective present")
        
        if self.calculate_technical_density(content) > 3:
            strengths.append("Good technical depth")
        
        if content.count('?') > 0:
            strengths.append("Engaging questioning style")
        
        return strengths
    
    def identify_zao_gaps(self, content: str) -> List[str]:
        """Identify areas where ZAO voice could be stronger"""
        
        gaps = []
        content_lower = content.lower()
        
        if 'insight' not in content_lower and 'analysis' not in content_lower:
            gaps.append("Could use more analytical language")
        
        if not any(word in content_lower for word in ['data', 'research', 'study']):
            gaps.append("Needs more data-driven evidence")
        
        if self.calculate_technical_density(content) < 2:
            gaps.append("Could increase technical depth")
        
        if content.count('?') == 0:
            gaps.append("Add thought-provoking questions")
        
        return gaps
    
    def get_sentence_length_suggestion(self, current: float, target: float) -> str:
        """Get sentence length improvement suggestion"""
        
        if current > target + 3:
            return f"Sentences are too long (avg {current:.1f} words). Break complex sentences into shorter ones for better readability."
        elif current < target - 3:
            return f"Sentences are too short (avg {current:.1f} words). Combine related ideas for more sophisticated flow."
        else:
            return "Sentence length is well-balanced."
    
    def get_vocabulary_suggestion(self, current: float, target: float) -> str:
        """Get vocabulary complexity suggestion"""
        
        if current > target + 0.1:
            return "Vocabulary is quite complex. Consider simplifying some technical terms for broader accessibility."
        elif current < target - 0.1:
            return "Vocabulary could be more sophisticated. Add more precise technical terms and varied word choices."
        else:
            return "Vocabulary complexity is appropriate for the audience."
    
    def identify_engagement_gaps(self, content: str, benchmark_patterns: Dict) -> List[Dict]:
        """Identify engagement pattern gaps"""
        
        gaps = []
        
        # Questions
        current_questions = (content.count('?') / len(content.split())) * 100
        target_questions = benchmark_patterns['questions_per_100_words']
        
        if current_questions < target_questions * 0.7:
            gaps.append({
                'area': 'questions',
                'current': current_questions,
                'target': target_questions,
                'suggestion': "Add more thought-provoking questions to increase engagement"
            })
        
        # Lists
        current_lists = len(re.findall(r'(\d+\.|•|\-\s)', content))
        target_lists = benchmark_patterns['lists_per_post']
        
        if current_lists < target_lists * 0.7:
            gaps.append({
                'area': 'lists',
                'current': current_lists,
                'target': target_lists,
                'suggestion': "Use more bullet points or numbered lists to improve scanability"
            })
        
        return gaps
    
    def generate_style_improvement_plan(self, content: str, title: str = "") -> Dict:
        """Generate comprehensive style improvement plan"""
        
        analysis = self.analyze_zao_content_style(content, title)
        
        improvement_plan = {
            'priority_improvements': [],
            'quick_wins': [],
            'long_term_goals': [],
            'zao_voice_enhancements': [],
            'specific_edits': []
        }
        
        # Prioritize improvements
        for improvement in analysis['improvement_areas']:
            if improvement['area'] in ['sentence_length', 'vocabulary_complexity']:
                improvement_plan['priority_improvements'].append(improvement)
            else:
                improvement_plan['quick_wins'].append(improvement)
        
        # ZAO voice enhancements
        zao_gaps = analysis['zao_alignment']['zao_gaps']
        for gap in zao_gaps:
            improvement_plan['zao_voice_enhancements'].append({
                'gap': gap,
                'enhancement': self.get_zao_enhancement_suggestion(gap)
            })
        
        # Specific edits
        improvement_plan['specific_edits'] = self.generate_specific_edits(content, analysis)
        
        return improvement_plan
    
    def get_zao_enhancement_suggestion(self, gap: str) -> str:
        """Get specific ZAO voice enhancement suggestion"""
        
        suggestions = {
            "Could use more analytical language": "Add phrases like 'data shows', 'analysis reveals', 'insights suggest'",
            "Needs more data-driven evidence": "Include specific metrics, percentages, or research citations",
            "Could increase technical depth": "Explain underlying protocols, mechanisms, or technical implementations",
            "Add thought-provoking questions": "End sections with questions like 'But what does this mean for...' or 'The real question is...'"
        }
        
        return suggestions.get(gap, "Consider strengthening ZAO's analytical and contrarian voice")
    
    def generate_specific_edits(self, content: str, analysis: Dict) -> List[Dict]:
        """Generate specific content edits"""
        
        edits = []
        
        # Check for weak openings
        first_sentence = content.split('.')[0] if '.' in content else content[:100]
        if len(first_sentence.split()) > 25:
            edits.append({
                'type': 'opening',
                'issue': 'First sentence is too long',
                'suggestion': 'Break the opening sentence into 2-3 shorter sentences for better hook'
            })
        
        # Check for paragraph length
        paragraphs = content.split('\n\n')
        long_paragraphs = [i for i, p in enumerate(paragraphs) if len(p.split()) > 80]
        
        if long_paragraphs:
            edits.append({
                'type': 'structure',
                'issue': f'{len(long_paragraphs)} paragraphs are too long',
                'suggestion': 'Break long paragraphs at natural transition points'
            })
        
        # Check for ZAO voice opportunities
        if 'insight' not in content.lower():
            edits.append({
                'type': 'voice',
                'issue': 'Missing analytical language',
                'suggestion': 'Add phrases like "Key insight:" or "Analysis shows:"'
            })
        
        return edits
    
    def export_style_analysis(self, content: str, title: str = "") -> str:
        """Export comprehensive style analysis"""
        
        print("✍️ Generating ZAO Style Analysis...")
        
        analysis = self.analyze_zao_content_style(content, title)
        improvement_plan = self.generate_style_improvement_plan(content, title)
        
        style_report = {
            'generated_at': datetime.now().isoformat(),
            'report_type': 'zao_style_analysis',
            'content_analysis': analysis,
            'improvement_plan': improvement_plan,
            'zao_voice_profile': self.zao_voice_profile,
            'style_benchmarks': self.style_benchmarks,
            'recommendations': {
                'immediate_actions': improvement_plan['priority_improvements'][:3],
                'voice_strengthening': improvement_plan['zao_voice_enhancements'],
                'content_optimization': improvement_plan['specific_edits']
            }
        }
        
        filename = f"zao_style_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(style_report, f, indent=2, default=str)
        
        print(f"📄 Style analysis saved: {filename}")
        return filename

def main():
    """Test ZAO style optimizer"""
    
    # Sample ZAO content for analysis
    sample_content = """
    The crypto market is experiencing unprecedented volatility, but the real story isn't in the price charts. 
    
    After analyzing transaction data from the past 30 days, three patterns emerge that most traders are missing. 
    
    First, institutional accumulation is happening at levels we haven't seen since 2021. However, this isn't the narrative being pushed in mainstream media.
    
    The data shows that while retail investors are selling, smart money is quietly building positions. This contrarian signal suggests we're approaching a significant inflection point.
    
    But what does this mean for builders in the space? The real opportunity isn't in trading these movements, but in understanding the underlying infrastructure shifts they represent.
    """
    
    optimizer = ZAOStyleOptimizer()
    
    print("✍️ ZAO Style Optimization Analysis")
    print("=" * 50)
    
    # Analyze sample content
    analysis = optimizer.analyze_zao_content_style(sample_content, "The Hidden Crypto Signals Everyone's Missing")
    
    print(f"\n📊 Content Metrics:")
    metrics = analysis['content_metrics']
    print(f"  Word Count: {metrics['word_count']}")
    print(f"  Avg Sentence Length: {metrics['avg_sentence_length']:.1f} words")
    print(f"  Reading Time: {metrics['reading_time_minutes']} minutes")
    
    print(f"\n🎯 ZAO Voice Alignment:")
    alignment = analysis['zao_alignment']
    print(f"  Alignment Score: {alignment['alignment_score']:.2f}")
    print(f"  Strengths: {', '.join(alignment['zao_strengths'])}")
    
    if alignment['zao_gaps']:
        print(f"  Areas for Improvement: {', '.join(alignment['zao_gaps'])}")
    
    print(f"\n📈 Style Scores:")
    scores = analysis['style_scores']
    print(f"  Vocabulary Complexity: {scores['vocabulary_complexity']:.2f}")
    print(f"  Technical Density: {scores['technical_density']:.1f}")
    print(f"  Engagement Score: {scores['engagement_score']:.2f}")
    
    # Generate improvement plan
    improvement_plan = optimizer.generate_style_improvement_plan(sample_content, "The Hidden Crypto Signals Everyone's Missing")
    
    print(f"\n🚀 Priority Improvements:")
    for improvement in improvement_plan['priority_improvements']:
        print(f"  • {improvement['area']}: {improvement['suggestion']}")
    
    print(f"\n✨ ZAO Voice Enhancements:")
    for enhancement in improvement_plan['zao_voice_enhancements']:
        print(f"  • {enhancement['enhancement']}")
    
    # Export full analysis
    print(f"\n📄 Generating Complete Style Analysis...")
    report_file = optimizer.export_style_analysis(sample_content, "The Hidden Crypto Signals Everyone's Missing")
    
    print(f"\n✅ ZAO Style Analysis Complete!")
    print(f"📊 Detailed report: {report_file}")

if __name__ == "__main__":
    main()
