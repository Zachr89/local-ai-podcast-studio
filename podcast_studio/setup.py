"""Setup script to download TTS models."""
from TTS.api import TTS


def main():
    """Download default TTS models."""
    print("📦 Downloading TTS models...")
    print("This is a one-time setup and may take a few minutes.\n")
    
    # Download default model
    model_name = "tts_models/en/ljspeech/tacotron2-DDC"
    print(f"Downloading: {model_name}")
    
    tts = TTS(model_name=model_name)
    
    print("\n✅ Setup complete! You're ready to generate podcasts.")
    print("Run: podcast-studio")


if __name__ == "__main__":
    main()
