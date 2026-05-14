"""Command-line interface for podcast generation."""
import argparse
from pathlib import Path

from .config import settings
from .extractor import ContentExtractor
from .scripter import DialogueScripter
from .synthesizer import PodcastSynthesizer


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Generate podcast from article URL or file"
    )
    parser.add_argument(
        "source",
        help="URL or path to file (PDF, markdown, text)"
    )
    parser.add_argument(
        "-o", "--output",
        default="podcast.wav",
        help="Output filename (default: podcast.wav)"
    )
    parser.add_argument(
        "--voice-style",
        choices=["conversational", "formal", "casual"],
        default="conversational",
        help="Dialogue style (default: conversational)"
    )
    
    args = parser.parse_args()
    
    print("🎙️  Local AI Podcast Studio - CLI")
    print(f"Source: {args.source}")
    print(f"Output: {args.output}\n")
    
    # Determine if source is URL or file
    is_url = args.source.startswith(('http://', 'https://'))
    
    # Extract content
    print("📄 Extracting content...")
    extractor = ContentExtractor(max_length=settings.max_article_length)
    content_data = extractor.extract(args.source, is_url=is_url)
    print(f"   Title: {content_data['title']}")
    print(f"   Length: {len(content_data['content'])} characters\n")
    
    # Generate script
    print("✍️  Generating dialogue script...")
    scripter = DialogueScripter()
    script = scripter.generate_script(
        title=content_data['title'],
        content=content_data['content']
    )
    print(f"   {len(script)} dialogue segments\n")
    
    # Synthesize audio
    print("🔊 Synthesizing speech (this may take a few minutes)...")
    synthesizer = PodcastSynthesizer(model_name=settings.tts_model)
    
    output_path = Path(args.output)
    output_file = synthesizer.synthesize_podcast(
        script=script,
        output_path=output_path.parent or Path('.'),
        title=output_path.stem
    )
    
    print(f"\n✅ Done! Podcast saved to: {output_file}")


if __name__ == "__main__":
    main()
