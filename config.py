import os
from dotenv import load_dotenv


load_dotenv()

class Config:

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    INPUT_VIDEO_DIR = os.path.join(BASE_DIR, "input_videos")
    OUTPUT_AUDIO_DIR = os.path.join(BASE_DIR, "temp_audio")
    OUTPUT_TRANSCRIPT_DIR = os.path.join(BASE_DIR, "output_transcripts")
    OUTPUT_VIDEO_DIR = os.path.join(BASE_DIR, "output_videos")
    OUTPUT_REPORTS_DIR = os.path.join(BASE_DIR, "output_reports")

    AUDIO_FORMAT = "wav"
    SAMPLE_RATE = 16000
    WHISPER_MODEL = "base"  # tiny, base, small, medium, large

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    AI_MODEL = "gpt-3.5-turbo"

    MIN_DURATION = 10.0  # Минимальная длительность сегмента
    MAX_DURATION = 90.0  # Максимальная длительность сегмента
    MAX_GAP = 1.5  # Максимальная пауза между сегментами

    for directory in [INPUT_VIDEO_DIR, OUTPUT_AUDIO_DIR, OUTPUT_TRANSCRIPT_DIR,
                      OUTPUT_VIDEO_DIR, OUTPUT_REPORTS_DIR]:
        os.makedirs(directory, exist_ok=True)

