import logging
from typing import Dict, List

from src.video_processor.audio_extractor import AudioExtractor
from src.video_processor.transcriber import Transcriber
from src.video_processor.segment_analyzer import SegmentAnalyzer
from src.video_processor.ai_analyzer import AIAnalyzer
from src.video_processor.utils import get_video_files
from config import Config
from src.video_processor.video_cutter import VideoCutter


class VideoProcessor:
    """
    Основной класс для обработки видео через весь pipeline
    """

    def __init__(self, content_type: str = "general", buffer_seconds: float = 2.0):
        self.logger = logging.getLogger(__name__)
        self.config = Config()
        self.content_type = content_type
        self.buffer_seconds = buffer_seconds

        self.audio_extractor = AudioExtractor()
        self.transcriber = Transcriber()
        self.segment_analyzer = SegmentAnalyzer()
        self.ai_analyzer = AIAnalyzer(content_type=content_type)
        self.video_cutter = VideoCutter(buffer_seconds=buffer_seconds)


    def process_video(self, video_path: str,
                      max_gap: float = 1.5,
                      min_duration: float = 10.0,
                      max_duration: float = 90.0) -> Dict:
        """
        Обрабатывает одно видео через весь pipeline
        """

        self.logger.info(f"Начинаем обработку: {video_path}")

        try:
            # 1. Извлекаем аудио
            audio_file = self.audio_extractor.extract_audio_from_video(video_path)
            if not audio_file:
                raise Exception("Не удалось извлечь аудио")

            # 2. Транскрибируем
            audio_files = {video_path: audio_file}
            transcription_results = self.transcriber.process_audio_files(audio_files)

            if video_path not in transcription_results:
                raise Exception("Транскрипция не удалась")

            transcription_data = transcription_results[video_path]

            # 3. Семантическая сегментация с оптимальными настройками
            analysis_result = self.segment_analyzer.analyze_transcription(
                transcription_data['saved_path'],
                min_duration=min_duration,
                max_duration=max_duration,
                max_gap=max_gap
            )

            if not analysis_result:
                raise Exception("Семантический анализ не удался")

            # 4. AI анализ
            segments_with_ai = self.ai_analyzer.analyze_and_enrich_segments(
                analysis_result['semantic_segments']
            )

            # 5. Сохраняем финальные результаты
            final_result = {
                'video_file': video_path,
                'audio_file': audio_file,
                'transcription_file': transcription_data['saved_path'],
                'analysis_file': self.segment_analyzer.save_analysis(analysis_result),
                'segments_count': len(segments_with_ai),
                'segments': segments_with_ai,
                'total_duration': analysis_result['analysis_metrics']['total_semantic_duration'],
                'processing_stats': {
                    'original_segments': analysis_result['original_segments_count'],
                    'semantic_segments': len(segments_with_ai),
                    'coverage': analysis_result['analysis_metrics']['coverage_percentage'],
                    'settings_used': {
                        'max_gap': max_gap,
                        'min_duration': min_duration,
                        'max_duration': max_duration
                    }
                }
            }

            self.logger.info(f"✓ Обработка завершена: {len(segments_with_ai)} сегментов с AI анализом")
            return final_result

        except Exception as e:
            self.logger.error(f"✗ Ошибка обработки видео: {e}")
            raise


    def process_all_videos(self,
                           max_gap: float = 1.5,
                           min_duration: float = 10.0,
                           max_duration: float = 90.0) -> List[Dict]:
        """Обрабатывает все видео с указанным типом контента"""

        video_files = get_video_files(self.config.INPUT_VIDEO_DIR)
        results = []

        for video_file in video_files:
            try:
                result = self.process_video(
                    video_file,
                    max_gap=max_gap,
                    min_duration=min_duration,
                    max_duration=max_duration
                )
                results.append(result)
            except Exception as e:
                self.logger.error(f"Не удалось обработать {video_file}: {e}")

        return results