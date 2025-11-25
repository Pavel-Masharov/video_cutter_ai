import logging
import json
import os

from src.video_processor.video_processor import VideoProcessor
from src.video_processor.video_cutter import VideoCutter
from config import Config

type_content = "political"

def run_service():
    """Запускаем весь pipeline и выводим статистику"""

    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

    print("🎬 === ПОЛНЫЙ VIDEO CUTTER PIPELINE (ОПТИМИЗИРОВАННЫЙ) ===")
    print("🚀 Анализ + транскрипция + сегментация + нарезка")
    print("⚡ Используем оптимальные настройки: max_gap=1.5s, duration=10-90s")
    print("=" * 70)

    config = Config()

    try:
        print("\n📊 Этап 1: AI анализ видео:")
        processor = VideoProcessor(type_content)

        results = processor.process_all_videos(
            max_gap=config.MAX_GAP,
            min_duration=config.MIN_DURATION,
            max_duration=config.MAX_DURATION
        )

        if not results:
            print("❌ Нет результатов обработки!")
            return

        print("\n✂️  Этап 2: Нарезка видео на сегменты...")
        video_cutter = VideoCutter()

        for result in results:
            video_name = os.path.basename(result['video_file'])
            print(f"\n🎥 Обрабатываем: {video_name}")

            stats = result['processing_stats']
            print(f"   📈 Статистика:")
            print(f"      • Исходных сегментов: {stats['original_segments']}")
            print(f"      • Семантических сегментов: {stats['semantic_segments']}")
            print(f"      • Покрытие: {stats['coverage']:.1f}%")
            print(f"      • Настройки: gap={stats['settings_used']['max_gap']}s, "
                  f"duration={stats['settings_used']['min_duration']}-{stats['settings_used']['max_duration']}s")

            output_paths = video_cutter.cut_all_segments(
                result['video_file'],
                result['segments']
            )

            video_cutter.print_clickbait_report(result['segments'])

            report = video_cutter.create_segments_report(result['segments'], output_paths)

            report_file = f"final_report_{len(output_paths)}_segments.json"
            report_path = os.path.join(config.OUTPUT_REPORTS_DIR, report_file)
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

            print(f"\n💾 Детальный отчет сохранен: {report_file}")
            print(f"\n✅ ФИНАЛЬНЫЕ ИТОГИ ДЛЯ {video_name}:")
            print(f"   • Всего сегментов: {report['total_segments']}")
            print(f"   • Успешно нарезано: {report['successful_cuts']}")
            print(f"   • Файлы сохранены в: {config.OUTPUT_VIDEO_DIR}")

            if output_paths:
                total_size = sum(os.path.getsize(path) for path in output_paths) / (1024 * 1024)
                print(f"   • Общий размер: {total_size:.1f} MB")

                print(f"\n📁 Созданные видео файлы:")
                for i, path in enumerate(output_paths, 1):
                    file_size = os.path.getsize(path) / (1024 * 1024)
                    filename = os.path.basename(path)
                    print(f"   {i:2d}. {filename} ({file_size:.1f} MB)")

    except Exception as e:
        logger.error(f"❌ Ошибка в pipeline: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_service()