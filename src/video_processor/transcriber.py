import os
import json
import logging
import whisper
import numpy as np
from moviepy.editor import AudioFileClip
from typing import Dict, List

from config import Config
from src.video_processor.utils import clean_filename


class Transcriber:

    def __init__(self, model_size: str = "base"):
        self.logger = logging.getLogger(__name__)
        self.config = Config()
        self.model_size = model_size
        self.model = None


    def load_model(self):
        self.logger.info(f"Загрузка модели Whisper: {self.model_size}")
        self.model = whisper.load_model(self.model_size)


    def load_audio_with_moviepy(self, audio_path: str):
        """Загружает аудио используя MoviePy и конвертирует в формат для Whisper"""

        self.logger.info(f"Загрузка аудио через MoviePy: {audio_path}")

        audio_clip = AudioFileClip(audio_path)
        audio_array = audio_clip.to_soundarray(fps=16000)

        # Если стерео, преобразуем в моно
        if len(audio_array.shape) > 1 and audio_array.shape[1] > 1:
            audio_array = audio_array.mean(axis=1)

        audio_clip.close()

        self.logger.info(f"Аудио загружено: {audio_array.shape} samples")
        return audio_array.astype(np.float32)


    def transcribe_audio(self, audio_path: str) -> Dict:
        self.logger.info(f"Транскрипция: {audio_path}")

        if not self.model:
            self.load_model()

        audio = self.load_audio_with_moviepy(audio_path)

        result = self.model.transcribe(
            audio,
            verbose=False,
            word_timestamps=True
        )

        self.logger.info(f"Транскрипция завершена: {len(result.get('segments', []))} сегментов")
        return result


    def save_transcription(self, transcription: Dict, audio_path: str, video_name: str) -> str:
        output_filename = f"{video_name}_transcription.json"
        output_path = os.path.join(self.config.OUTPUT_TRANSCRIPT_DIR, output_filename)

        transcription_with_meta = {
            "metadata": {
                "video_name": video_name,
                "audio_source": audio_path,
                "model_used": self.model_size
            },
            "transcription": transcription
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(transcription_with_meta, f, ensure_ascii=False, indent=2)

        self.logger.info(f"Транскрипция сохранена: {output_path}")
        return output_path


    def analyze_segments(self, transcription: Dict) -> List[Dict]:
        segments = []

        for i, segment in enumerate(transcription.get("segments", [])):
            segment_info = {
                "id": i,
                "start": round(segment["start"], 2),
                "end": round(segment["end"], 2),
                "duration": round(segment["end"] - segment["start"], 2),
                "text": segment["text"].strip(),
                "words": []
            }

            if "words" in segment:
                for word in segment["words"]:
                    word_info = {
                        "word": word.get("word", "").strip(),
                        "start": round(word.get("start", 0), 2),
                        "end": round(word.get("end", 0), 2)
                    }
                    segment_info["words"].append(word_info)

            segments.append(segment_info)

        self.logger.info(f"Проанализировано {len(segments)} сегментов")
        return segments


    def process_audio_files(self, audio_files: Dict[str, str]) -> Dict:
        results = {}

        self.load_model()

        for video_file, audio_file in audio_files.items():
            video_name = clean_filename(video_file)
            self.logger.info(f"Обработка: {video_name}")

            transcription = self.transcribe_audio(audio_file)
            saved_path = self.save_transcription(transcription, audio_file, video_name)
            segments = self.analyze_segments(transcription)

            results[video_file] = {
                "audio_file": audio_file,
                "transcription": transcription,
                "segments": segments,
                "saved_path": saved_path
            }

        return results