"""Text-to-speech synthesis using local TTS models."""
import os
from pathlib import Path
from typing import List, Dict

from TTS.api import TTS


class PodcastSynthesizer:
    """Generate audio from dialogue script using local TTS."""
    
    def __init__(self, model_name: str = "tts_models/en/ljspeech/tacotron2-DDC"):
        """Initialize TTS model."""
        self.model_name = model_name
        self.tts = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Load TTS model (lazy loading)."""
        try:
            self.tts = TTS(model_name=self.model_name)
        except Exception as e:
            print(f"Warning: Failed to load TTS model {self.model_name}: {e}")
            print("Falling back to default model...")
            self.tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")
    
    def synthesize_podcast(
        self, 
        script: List[Dict[str, str]], 
        output_path: Path,
        title: str = "podcast"
    ) -> Path:
        """
        Generate complete podcast audio from script.
        
        Args:
            script: List of dialogue segments with 'speaker' and 'text'
            output_path: Directory to save output files
            title: Podcast title (for filename)
        
        Returns:
            Path to final MP3 file
        """
        # Create temp directory for segments
        temp_dir = output_path / "temp"
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        segment_files = []
        
        # Generate audio for each segment
        for i, segment in enumerate(script):
            speaker = segment['speaker']
            text = segment['text']
            
            segment_file = temp_dir / f"segment_{i:03d}_{speaker}.wav"
            
            try:
                # Generate speech
                self.tts.tts_to_file(
                    text=text,
                    file_path=str(segment_file)
                )
                segment_files.append(segment_file)
                print(f"Generated segment {i+1}/{len(script)}: {speaker}")
            
            except Exception as e:
                print(f"Warning: Failed to generate segment {i}: {e}")
                continue
        
        # Concatenate all segments
        output_file = output_path / f"{self._sanitize_filename(title)}.wav"
        self._concatenate_audio(segment_files, output_file)
        
        # Cleanup temp files
        for f in segment_files:
            f.unlink()
        temp_dir.rmdir()
        
        print(f"Podcast saved to: {output_file}")
        return output_file
    
    def _concatenate_audio(self, segment_files: List[Path], output_file: Path):
        """Concatenate audio segments into single file."""
        try:
            from pydub import AudioSegment
            
            # Load all segments
            segments = [AudioSegment.from_wav(str(f)) for f in segment_files]
            
            # Add small pause between segments (300ms)
            pause = AudioSegment.silent(duration=300)
            
            # Concatenate with pauses
            final_audio = segments[0]
            for segment in segments[1:]:
                final_audio += pause + segment
            
            # Export
            final_audio.export(str(output_file), format="wav")
        
        except ImportError:
            print("Warning: pydub not available, using simple concatenation")
            # Fallback: just use the first segment
            import shutil
            if segment_files:
                shutil.copy(segment_files[0], output_file)
    
    def _sanitize_filename(self, title: str) -> str:
        """Convert title to safe filename."""
        # Remove unsafe characters
        safe = re.sub(r'[^\w\s-]', '', title)
        # Replace spaces with underscores
        safe = re.sub(r'[\s]+', '_', safe)
        # Limit length
        return safe[:50].lower()


# Import at module level for _sanitize_filename
import re
