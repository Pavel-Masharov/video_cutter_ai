import os
import logging
from moviepy.editor import VideoFileClip
from pydub import AudioSegment
import tempfile
from typing import Optional, Dict

from config import Config
from src.video_processor.utils import clean_filename


class AudioExtractor:

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config = Config()


    def extract_audio_from_video(self, video_path: str) -> Optional[str]:
        """Извличение аудио из видеофайла и сохранение в формате WAV"""

        temp_audio_path = None

        try:
            self.logger.info(f"Extracting audio from: {video_path}")

            if not os.path.exists(video_path):
                self.logger.error(f"Video file not found: {video_path}")
                return None

            video_name = clean_filename(video_path)
            output_audio_path = os.path.join(
                self.config.OUTPUT_AUDIO_DIR,
                f"{video_name}.{self.config.AUDIO_FORMAT}"
            )

            with VideoFileClip(video_path) as video:
                if video.audio is None:
                    self.logger.error(f"No audio track found in {video_path}")
                    return None

                with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                    temp_audio_path = temp_file.name

                video.audio.write_audiofile(temp_audio_path, verbose=False, logger=None)

            self._convert_audio_for_whisper(temp_audio_path, output_audio_path)

            self.logger.info(f"Audio extracted: {output_audio_path}")
            return output_audio_path

        except Exception as e:
            self.logger.error(f"Error: {str(e)}")
            return None

        finally:
            if temp_audio_path and os.path.exists(temp_audio_path):
                try:
                    os.unlink(temp_audio_path)
                except:
                    pass


    def _convert_audio_for_whisper(self, input_path: str, output_path: str):
        """Преобразование аудио в формат, совместимый с Whisper (16kHz, mono, WAV)"""

        try:
            audio = AudioSegment.from_file(input_path)
            audio = audio.set_frame_rate(self.config.SAMPLE_RATE)
            audio = audio.set_channels(1)
            audio.export(output_path, format="wav")

        except Exception as e:
            self.logger.error(f"Conversion error: {str(e)}")
            raise


    def batch_extract_audio(self, video_files: list) -> Dict[str, str]:
        """Извлечение аудио из нескольких видеофайлов"""

        results = {}

        for video_file in video_files:
            audio_file = self.extract_audio_from_video(video_file)
            if audio_file:
                results[video_file] = audio_file

        return results