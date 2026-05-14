"""Generate natural dialogue scripts from article content."""
import re
from typing import List, Dict


class DialogueScripter:
    """Convert article content into podcast dialogue."""
    
    def __init__(self):
        self.host_names = ["Alex", "Jordan"]
    
    def generate_script(self, title: str, content: str) -> List[Dict[str, str]]:
        """
        Generate a podcast script with two hosts discussing the content.
        
        Args:
            title: Article title
            content: Article content
        
        Returns:
            List of dialogue segments with 'speaker' and 'text' keys
        """
        script = []
        
        # Intro
        script.append({
            'speaker': self.host_names[0],
            'text': f"Hey everyone, welcome back! Today we're diving into something really interesting: {title}."
        })
        
        script.append({
            'speaker': self.host_names[1],
            'text': "Yeah, I've been looking forward to this one. Let's break it down."
        })
        
        # Split content into chunks (simulate sections)
        chunks = self._split_into_chunks(content)
        
        for i, chunk in enumerate(chunks):
            # Alternate speakers
            speaker_idx = i % 2
            
            # Add natural transitions
            if i > 0 and i % 3 == 0:
                transition = self._get_transition()
                script.append({
                    'speaker': self.host_names[(speaker_idx + 1) % 2],
                    'text': transition
                })
            
            # Add the content
            processed_chunk = self._make_conversational(chunk)
            script.append({
                'speaker': self.host_names[speaker_idx],
                'text': processed_chunk
            })
            
            # Occasional acknowledgments
            if i % 4 == 3 and i < len(chunks) - 1:
                script.append({
                    'speaker': self.host_names[(speaker_idx + 1) % 2],
                    'text': self._get_acknowledgment()
                })
        
        # Outro
        script.append({
            'speaker': self.host_names[0],
            'text': "So that's the breakdown. Pretty fascinating stuff when you think about it."
        })
        
        script.append({
            'speaker': self.host_names[1],
            'text': "Absolutely. Thanks for tuning in everyone—we'll catch you in the next episode!"
        })
        
        return script
    
    def _split_into_chunks(self, content: str, chunk_size: int = 400) -> List[str]:
        """Split content into speakable chunks."""
        # Split by sentences
        sentences = re.split(r'(?<=[.!?])\s+', content)
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            if current_length + sentence_length > chunk_size and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [sentence]
                current_length = sentence_length
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks[:15]  # Limit to first 15 chunks for reasonable podcast length
    
    def _make_conversational(self, text: str) -> str:
        """Add conversational filler to make text sound more natural."""
        # Add occasional "So" or "Now" at the beginning
        starters = ["So, ", "Now, ", "Here's the thing: ", "Get this: ", ""]
        starter = starters[hash(text) % len(starters)]
        
        # Replace some "and" with "and actually" or "plus"
        text = re.sub(r'\band\b', lambda m: ['and', 'and actually', 'plus'][hash(m.group()) % 3], text, count=2)
        
        return starter + text
    
    def _get_transition(self) -> str:
        """Get a natural transition phrase."""
        transitions = [
            "That's a great point. What else?",
            "Interesting. Let's keep going.",
            "Right, and there's more to this.",
            "Yeah, and it gets even better.",
            "Okay, so building on that..."
        ]
        return transitions[hash('transition') % len(transitions)]
    
    def _get_acknowledgment(self) -> str:
        """Get a natural acknowledgment."""
        acknowledgments = [
            "Mhmm, that makes sense.",
            "Right, right.",
            "Totally.",
            "I see what you mean.",
            "Yeah, for sure."
        ]
        return acknowledgments[hash('ack') % len(acknowledgments)]
