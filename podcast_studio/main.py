"""Main entry point for the application."""
import sys
import uvicorn

from .config import settings


def main():
    """Start the web server."""
    print(f"""
    🎙️  Local AI Podcast Studio
    
    Starting server at http://{settings.host}:{settings.port}
    
    Open your browser and start creating podcasts!
    Press Ctrl+C to stop.
    """)
    
    uvicorn.run(
        "podcast_studio.api:app",
        host=settings.host,
        port=settings.port,
        reload=False
    )


if __name__ == "__main__":
    main()
