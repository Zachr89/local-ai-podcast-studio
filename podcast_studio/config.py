"""Configuration management."""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Server
    host: str = "127.0.0.1"
    port: int = 8765
    
    # Stripe (monetization)
    stripe_secret_key: str = ""
    stripe_publishable_key: str = ""
    stripe_webhook_secret: str = ""
    
    # Content processing
    max_article_length: int = 50000
    output_dir: Path = Path("./podcasts")
    
    # TTS configuration
    tts_model: str = "tts_models/en/ljspeech/tacotron2-DDC"
    voice_speaker_1: str = "p225"
    voice_speaker_2: str = "p226"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Ensure output directory exists
settings.output_dir.mkdir(parents=True, exist_ok=True)
