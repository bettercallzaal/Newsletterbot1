#!/usr/bin/env python3
"""
Enhanced Response Generator
Generates responses in @thezao's style based on analyzed writing patterns
"""

import json
import re
import random
from typing import Dict, List, Optional
from dataclasses import dataclass
from style_analyzer import StyleProfile, WritingStyleAnalyzer

@dataclass
class ResponseTemplate:
    """Template for generating responses"""
    opening_styles: List[str]
    transition_phrases: List[str]
    analytical_phrases: List[str]
    personal_insight_starters: List[str]
    conclusion_styles: List[str]
    call_to_action_styles: List[str]

class EnhancedResponseGenerator:
    """Generate responses that match @thezao's writing style"""
    
    def __init__(self, style_profile_path: Optional[str] = None):
        self.style_profile = None
        if style_profile_path:
            try:
                analyzer = WritingStyleAnalyzer()
                self.style_profile = analyzer.load_style_profile(style_profile_path)
            except FileNotFoundError:
                print(f"⚠️ Style profile not found at {style_profile_path}, using default style")
        
        self.templates = ResponseTemplate(
            opening_styles=[
                "This piece on {topic} really got me thinking about {aspect}.",
                "I find {author}'s perspective on {topic} particularly compelling because {reason}.",
                "The intersection of {topic} and {related_field} that {author} explores here touches on something I've been pondering lately.",
                "There's something fascinating about how {author} approaches {topic} in this piece.",
                "Reading this made me reflect on my own experiences with {topic}."
            ],
            
            transition_phrases=[
                "What strikes me most is",
                "Here's what I find particularly interesting:",
                "But here's the thing that really caught my attention:",
                "This connects to something broader I've been observing:",
                "What this really highlights is"
            ],
            
            analytical_phrases=[
                "When we examine this more closely,",
                "If we dig deeper into this concept,",
                "The underlying pattern here suggests",
                "This raises some important questions about",
                "The implications of this extend beyond just"
            ],
            
            personal_insight_starters=[
                "In my experience,",
                "I've noticed that",
                "From my perspective,",
                "What I've learned is that",
                "My own journey with {topic} has taught me that"
            ],
            
            conclusion_styles=[
                "Ultimately, what {author} is highlighting is the need for",
                "This brings us back to a fundamental question:",
                "The real opportunity here lies in",
                "What excites me most about this direction is",
                "Looking forward, I think the key will be"
            ],
            
            call_to_action_styles=[
                "I'd love to hear your thoughts on this - especially if you've had different experiences.",
                "What's your take on {specific_aspect}? Have you seen similar patterns?",
                "I'm curious about how others in the {field} community view this.",
                "Would love to continue this conversation - what aspects resonate most with you?",
                "What questions does this raise for you about the future of {topic}?"
            ]
        )
    
    def extract_key_themes(self, content: Dict) -> Dict[str, str]:
        """Extract key themes and topics from content"""
        title = content.get('title', '')
        excerpt = content.get('excerpt', '')
        tags = content.get('tags', [])
        category = content.get('category', '')
        
        # Simple keyword extraction (would use more sophisticated NLP in practice)
        combined_text = f"{title} {excerpt} {' '.join(tags)}"
        
        themes = {
            'primary_topic': category,
            'secondary_topics': tags[:2] if len(tags) > 1 else [category],
            'main_concept': self._extract_main_concept(title),
            'related_fields': self._identify_related_fields(combined_text, category)
        }
        
        return themes
    
    def _extract_main_concept(self, title: str) -> str:
        """Extract the main concept from a title"""
        # Remove common words and extract key concept
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        words = [w.lower() for w in re.findall(r'\b[a-zA-Z]+\b', title) if w.lower() not in stop_words]
        
        # Return the longest word as main concept (simplified approach)
        return max(words, key=len) if words else "innovation"
    
    def _identify_related_fields(self, text: str, primary_category: str) -> List[str]:
        """Identify related fields based on content"""
        field_mappings = {
            'tech': ['business', 'design', 'society', 'ethics'],
            'music': ['technology', 'culture', 'business', 'psychology'],
            'art': ['technology', 'culture', 'philosophy', 'society']
        }
        
        return field_mappings.get(primary_category, ['innovation', 'culture'])
    
    def generate_opening(self, content: Dict, themes: Dict) -> str:
        """Generate an engaging opening paragraph"""
        template = random.choice(self.templates.opening_styles)
        
        return template.format(
            topic=themes['primary_topic'],
            author=content.get('author', 'the author'),
            aspect=themes['main_concept'],
            reason=f"it challenges conventional thinking about {themes['primary_topic']}",
            related_field=random.choice(themes['related_fields'])
        )
    
    def generate_analysis_section(self, content: Dict, themes: Dict) -> str:
        """Generate analytical content section"""
        transition = random.choice(self.templates.transition_phrases)
        analytical_start = random.choice(self.templates.analytical_phrases)
        
        # Generate key points based on content
        key_points = self._generate_key_points(content, themes)
        
        analysis = f"{transition} {analytical_start.lower()}\n\n"
        
        for i, point in enumerate(key_points, 1):
            analysis += f"{i}. **{point['title']}**: {point['description']}\n\n"
        
        return analysis
    
    def _generate_key_points(self, content: Dict, themes: Dict) -> List[Dict]:
        """Generate key analytical points"""
        category = themes['primary_topic']
        
        point_templates = {
            'tech': [
                {"title": "Technical Innovation", "description": f"The technical approach to {themes['main_concept']} represents a significant shift in how we think about implementation and scalability."},
                {"title": "Human Impact", "description": f"Beyond the technical aspects, this has profound implications for how people interact with {category} in their daily lives."},
                {"title": "Industry Evolution", "description": f"This trend reflects broader changes happening across the {category} industry right now."}
            ],
            'music': [
                {"title": "Creative Process", "description": f"The way this approaches {themes['main_concept']} offers new possibilities for artistic expression and creativity."},
                {"title": "Artist-Audience Connection", "description": f"This creates new pathways for musicians to connect with their audience in meaningful ways."},
                {"title": "Industry Transformation", "description": f"We're seeing how {themes['main_concept']} is reshaping the entire music ecosystem."}
            ],
            'art': [
                {"title": "Artistic Expression", "description": f"This opens up new dimensions of {themes['main_concept']} that weren't possible before."},
                {"title": "Cultural Impact", "description": f"The cultural implications of this approach to {category} extend far beyond the art world itself."},
                {"title": "Accessibility", "description": f"This democratizes access to {themes['main_concept']} in ways that could transform who gets to participate."}
            ]
        }
        
        return point_templates.get(category, point_templates['tech'])[:2]  # Return 2 key points
    
    def generate_personal_insights(self, content: Dict, themes: Dict) -> str:
        """Generate personal insights section"""
        starter = random.choice(self.templates.personal_insight_starters)
        
        insight_templates = {
            'tech': f"technology works best when it amplifies human capabilities rather than replacing them entirely. {themes['main_concept']} is a perfect example of this principle in action.",
            'music': f"the most powerful musical innovations happen at the intersection of technology and human emotion. This piece captures that dynamic beautifully.",
            'art': f"authentic artistic expression finds a way to shine through, regardless of the medium or technology involved. What matters is the human story being told."
        }
        
        category = themes['primary_topic']
        insight = insight_templates.get(category, f"innovation thrives when we balance technical possibility with human needs and values.")
        
        return f"## My Perspective\n\n{starter.format(topic=themes['primary_topic'])} {insight}\n\n"
    
    def generate_conclusion(self, content: Dict, themes: Dict) -> str:
        """Generate conclusion section"""
        conclusion_start = random.choice(self.templates.conclusion_styles)
        call_to_action = random.choice(self.templates.call_to_action_styles)
        
        conclusion_content = {
            'tech': "thoughtful integration of new technologies with existing human workflows and values",
            'music': "preserving the human element while embracing technological possibilities",
            'art': "maintaining authenticity while exploring new forms of creative expression"
        }
        
        category = themes['primary_topic']
        content_text = conclusion_content.get(category, "balancing innovation with human-centered design")
        
        conclusion = conclusion_start.format(author=content.get('author', 'the author'))
        conclusion += f" {content_text}.\n\n"
        
        # Add call to action
        specific_aspect = f"the role of {themes['main_concept']} in shaping {category}"
        cta = call_to_action.format(
            specific_aspect=specific_aspect,
            field=category,
            topic=themes['primary_topic']
        )
        
        conclusion += f"## Let's Discuss\n\n{cta}"
        
        return conclusion
    
    def generate_full_response(self, content: Dict) -> str:
        """Generate a complete response to the content"""
        themes = self.extract_key_themes(content)
        
        # Build the response
        response_parts = []
        
        # Title
        response_parts.append(f"# Thoughts on: {content.get('title', 'Untitled')}")
        response_parts.append("")
        
        # Opening
        opening = self.generate_opening(content, themes)
        response_parts.append(opening)
        response_parts.append("")
        
        # Quote the original excerpt
        if content.get('excerpt'):
            response_parts.append(f"> {content['excerpt']}")
            response_parts.append(f"> — [@{content.get('author', 'author')}]({content.get('url', '#')})")
            response_parts.append("")
        
        # Analysis
        analysis = self.generate_analysis_section(content, themes)
        response_parts.append("## Key Observations")
        response_parts.append("")
        response_parts.append(analysis)
        
        # Personal insights
        insights = self.generate_personal_insights(content, themes)
        response_parts.append(insights)
        
        # Conclusion
        conclusion = self.generate_conclusion(content, themes)
        response_parts.append("## Looking Forward")
        response_parts.append("")
        response_parts.append(conclusion)
        
        # Add style-specific elements if profile is available
        if self.style_profile:
            response_parts = self._apply_style_adjustments(response_parts)
        
        return "\n".join(response_parts)
    
    def _apply_style_adjustments(self, response_parts: List[str]) -> List[str]:
        """Apply style-specific adjustments based on the style profile"""
        # This would adjust sentence length, vocabulary, etc. based on the profile
        # For now, just add some style-specific elements
        
        if self.style_profile.writing_voice == 'analytical':
            # Add more analytical language
            pass
        elif self.style_profile.writing_voice == 'conversational':
            # Make it more conversational
            pass
        
        return response_parts

def main():
    """Example usage"""
    generator = EnhancedResponseGenerator()
    
    # Example content
    sample_content = {
        'title': 'The Future of AI in Music Production',
        'author': 'musictech_writer',
        'url': 'https://paragraph.com/@musictech_writer/ai-music-production',
        'excerpt': 'Exploring how artificial intelligence is revolutionizing the way we create and produce music, while maintaining the human element that makes music truly meaningful.',
        'tags': ['ai', 'music', 'technology', 'production'],
        'category': 'music'
    }
    
    print("🎵 Generating response to music/tech content...")
    response = generator.generate_full_response(sample_content)
    
    print("\n" + "="*60)
    print(response)
    print("="*60)
    
    # Save to file
    filename = "sample_response.md"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(response)
    
    print(f"\n💾 Response saved to {filename}")

if __name__ == "__main__":
    main()
