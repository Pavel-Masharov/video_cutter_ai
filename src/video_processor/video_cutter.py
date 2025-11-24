import os
import logging
from typing import List, Dict

from moviepy.editor import VideoFileClip
from moviepy.video.fx.all import fadein, fadeout  # Добавляем импорт
from config import Config


class VideoCutter:
    """
    Класс для нарезки видео по сегментам (без текстовых накладок)
    """

    def __init__(self, buffer_seconds: float = 2.0):
        self.logger = logging.getLogger(__name__)
        self.config = Config()
        self.buffer_seconds = buffer_seconds

    def cut_video_segment(self, video_path: str, segment: Dict, output_dir: str = None) -> str:
        """
        Вырезает сегмент из видео с буфером и плавными переходами
        """

        if output_dir is None:
            output_dir = self.config.OUTPUT_VIDEO_DIR

        try:
            self.logger.info(f"Нарезка сегмента: {segment['start']:.1f}s - {segment['end']:.1f}s")

            with VideoFileClip(video_path) as video:
                # Добавляем буфер к началу и концу, если возможно
                start_time = max(0, segment['start'] - self.buffer_seconds)
                end_time = min(video.duration, segment['end'] + self.buffer_seconds)

                self.logger.info(f"С буфером: {start_time:.1f}s - {end_time:.1f}s")

                segment_clip = video.subclip(start_time, end_time)

                video_name = os.path.splitext(os.path.basename(video_path))[0]
                segment_id = segment.get('id', 0)
                title = segment.get('recommended_title', 'Интересный момент')

                clean_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
                clean_title = clean_title.replace(' ', '_')[:30]

                output_filename = f"{video_name}_segment_{segment_id + 1}_{clean_title}.mp4"
                output_path = os.path.join(output_dir, output_filename)

                segment_clip = segment_clip.fx(fadein, 0.5).fx(fadeout, 0.5)

                segment_clip.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    temp_audiofile='temp-audio.m4a',
                    remove_temp=True,
                    verbose=False,
                    logger=None
                )

                segment_clip.close()

            self.logger.info(f"Сегмент сохранен: {output_path}")
            return output_path

        except Exception as e:
            self.logger.error(f"Ошибка нарезки сегмента: {e}")
            raise


    def cut_all_segments(self, video_path: str, segments: List[Dict]) -> List[str]:
        """
        Вырезает все сегменты из видео
        """

        output_paths = []

        self.logger.info(f"Начинаем нарезку {len(segments)} сегментов...")

        for i, segment in enumerate(segments):
            try:
                output_path = self.cut_video_segment(video_path, segment)
                output_paths.append(output_path)

                title = segment.get('recommended_title', 'Интересный момент')
                self.logger.info(f"✓ Сегмент {i + 1}/{len(segments)} готов: '{title}'")

            except Exception as e:
                self.logger.error(f"✗ Ошибка нарезки сегмента {i + 1}: {e}")
                continue

        self.logger.info(f"Нарезка завершена: {len(output_paths)}/{len(segments)} сегментов сохранено")
        return output_paths


    def create_segments_report(self, segments: List[Dict], output_paths: List[str]) -> Dict:
        """
        Создает отчет о нарезанных сегментах с кликбейтными заголовками
        """

        report = {
            'total_segments': len(segments),
            'successful_cuts': len(output_paths),
            'clickbait_titles_used': [],
            'segments_details': []
        }

        for i, (segment, output_path) in enumerate(zip(segments, output_paths)):
            # Собираем все кликбейтные заголовки для отчета
            clickbait_titles = segment.get('clickbait_titles', [])
            report['clickbait_titles_used'].extend(clickbait_titles)

            segment_info = {
                'segment_id': i + 1,
                'original_timing': f"{segment['start']:.1f}s - {segment['end']:.1f}s",
                'duration': f"{segment['duration']:.1f}s",
                'content_type': segment.get('ai_analysis', {}).get('content_type', 'unknown'),
                'main_topic': segment.get('ai_analysis', {}).get('main_topic', 'unknown'),
                'recommended_title': segment.get('recommended_title', 'No title'),
                'all_titles': clickbait_titles,
                'output_file': output_path,
                'file_size': f"{os.path.getsize(output_path) / (1024 * 1024):.1f} MB" if os.path.exists(
                    output_path) else 'N/A'
            }
            report['segments_details'].append(segment_info)

        return report


    def print_clickbait_report(self, segments: List[Dict]):
        """
        Выводит красивый отчет с кликбейтными заголовками в консоль
        """

        print("\n" + "=" * 70)
        print("🎬 КЛИКБЕЙТНЫЕ ЗАГОЛОВКИ ДЛЯ ВИДЕО СЕГМЕНТОВ")
        print("=" * 70)

        for i, segment in enumerate(segments):
            analysis = segment.get('ai_analysis', {})
            titles = segment.get('clickbait_titles', [])
            recommended = segment.get('recommended_title', 'Интересный момент')

            print(f"\n📹 СЕГМЕНТ {i + 1}: {segment['start']:.1f}s - {segment['end']:.1f}s ({segment['duration']:.1f}с)")
            print(f"   📝 Тип: {analysis.get('content_type', 'unknown')}")
            print(f"   🎯 Тема: {analysis.get('main_topic', 'unknown')}")
            print(f"   💡 Кратко: {analysis.get('summary', 'N/A')}")
            print(f"   🏆 РЕКОМЕНДУЕМЫЙ ЗАГОЛОВОК: '{recommended}'")

            if titles:
                print("   📋 ВСЕ ВАРИАНТЫ ЗАГОЛОВКОВ:")
                for j, title in enumerate(titles, 1):
                    print(f"      {j}. {title}")

        print("\n" + "=" * 70)
        print(f"🎉 Всего сегментов: {len(segments)}")
        print("=" * 70)

