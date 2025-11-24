import os
import logging
import json
from typing import Dict, List, Optional
from config import Config


class SegmentAnalyzer:

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config = Config()


    def load_transcription(self, transcription_path: str) -> Optional[Dict]:
        try:
            with open(transcription_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.logger.info(f"Транскрипция загружена: {transcription_path}")
            return data

        except Exception as e:
            self.logger.error(f"Ошибка загрузки транскрипции: {e}")
            return None


    def group_segments_by_time_gap(self, segments: List[Dict], max_gap: float = 2.0) -> List[List[Dict]]:
        """
        Группирует сегменты по временным промежуткам
        """

        if not segments:
            return []

        groups = []
        current_group = [segments[0]]

        for i in range(1, len(segments)):
            current_segment = segments[i]
            previous_segment = segments[i - 1]

            gap = current_segment['start'] - previous_segment['end']

            if gap <= max_gap:
                current_group.append(current_segment)
            else:
                groups.append(current_group)
                current_group = [current_segment]

        if current_group:
            groups.append(current_group)

        self.logger.info(f"Создано {len(groups)} групп по временным промежуткам (max_gap={max_gap}с)")
        return groups


    def create_semantic_segments(self, segment_groups: List[List[Dict]],
                                 min_duration: float = 15.0,
                                 max_duration: float = 120.0) -> List[Dict]:  # Уменьшил до 2 минут
        """
        Создает семантические сегменты

        Теперь разбиваем длинные сегменты на части по 2 минуты максимум
        """

        semantic_segments = []

        for i, group in enumerate(segment_groups):
            if not group:
                continue

            group_start = group[0]['start']
            group_end = group[-1]['end']
            group_duration = group_end - group_start

            if group_duration < min_duration:
                self.logger.debug(f"Группа {i} слишком короткая: {group_duration:.1f}с - пропускаем")
                continue

            # Разбиваем длинные сегменты на части по 2 минуты
            if group_duration > max_duration:
                self.logger.info(f"Группа {i} длинная: {group_duration:.1f}с, разбиваем на части по {max_duration}с")
                sub_segments = self._split_long_segment(group, max_duration)
                semantic_segments.extend(sub_segments)
            else:
                segment_text = " ".join([seg['text'] for seg in group])

                semantic_segment = {
                    'id': len(semantic_segments),
                    'start': group_start,
                    'end': group_end,
                    'duration': group_duration,
                    'text': segment_text.strip(),
                    'segment_count': len(group),
                    'word_count': sum(len(seg.get('words', [])) for seg in group),
                    'type': 'auto_grouped'
                }
                semantic_segments.append(semantic_segment)

        self.logger.info(f"Создано {len(semantic_segments)} семантических сегментов")
        return semantic_segments


    def _split_long_segment(self, segment_group: List[Dict], max_duration: float) -> List[Dict]:
        """Разбивает длинный сегмент на части по времени"""

        sub_segments = []
        current_chunk = []
        current_start = segment_group[0]['start']
        current_duration = 0

        for segment in segment_group:
            segment_duration = segment['end'] - segment['start']

            if current_duration + segment_duration <= max_duration:
                current_chunk.append(segment)
                current_duration += segment_duration
            else:
                # Создаем подсегмент из текущего чанка
                if current_chunk:
                    sub_segment = self._create_sub_segment(current_chunk, len(sub_segments), current_start)
                    sub_segments.append(sub_segment)
                    current_start = segment['start']  # Начинаем новый сегмент с текущего сегмента

                # Начинаем новый чанк
                current_chunk = [segment]
                current_duration = segment_duration

        # Добавляем последний чанк
        if current_chunk:
            sub_segment = self._create_sub_segment(current_chunk, len(sub_segments), current_start)
            sub_segments.append(sub_segment)

        return sub_segments


    def _create_sub_segment(self, segments: List[Dict], segment_id: int, start_time: float) -> Dict:
        """Создает подсегмент из списка сегментов"""

        end_time = segments[-1]['end']
        duration = end_time - start_time
        text = " ".join([seg['text'] for seg in segments])

        return {
            'id': segment_id,
            'start': start_time,
            'end': end_time,
            'duration': duration,
            'text': text.strip(),
            'segment_count': len(segments),
            'word_count': sum(len(seg.get('words', [])) for seg in segments),
            'type': 'split_from_long'
        }


    def filter_segments_by_duration(self, segments: List[Dict],
                                    min_duration: float = 15.0,
                                    max_duration: float = 120.0) -> List[Dict]:
        """
        Фильтрует сегменты по длительности
        """

        filtered = []

        for segment in segments:
            if min_duration <= segment['duration'] <= max_duration:
                filtered.append(segment)
            else:
                self.logger.debug(f"Сегмент {segment['id']} отфильтрован по длительности: {segment['duration']:.1f}с")

        self.logger.info(
            f"Отфильтровано: {len(filtered)}/{len(segments)} (длительность: {min_duration}-{max_duration}с)")
        return filtered


    def analyze_transcription(self, transcription_path: str,
                              min_duration: float = 15.0,
                              max_duration: float = 120.0,  # 2 минуты максимум
                              max_gap: float = 2.0) -> Optional[Dict]:  # Уменьшил промежуток
        """
        Основной метод анализа с улучшенными настройками
        """

        try:
            transcription_data = self.load_transcription(transcription_path)
            if not transcription_data:
                return None

            segments = transcription_data['transcription'].get('segments', [])
            self.logger.info(f"Анализ {len(segments)} сегментов")

            # Группируем с меньшим max_gap
            segment_groups = self.group_segments_by_time_gap(segments, max_gap)

            # Создаем семантические сегменты с разбиением длинных
            semantic_segments = self.create_semantic_segments(
                segment_groups, min_duration, max_duration
            )

            # Фильтруем по длительности
            filtered_segments = self.filter_segments_by_duration(
                semantic_segments, min_duration, max_duration
            )

            # Анализ качества группировки
            total_original_duration = sum(seg['end'] - seg['start'] for seg in segments)
            total_semantic_duration = sum(seg['duration'] for seg in filtered_segments)
            coverage = (total_semantic_duration / total_original_duration) * 100 if total_original_duration > 0 else 0

            result = {
                'metadata': transcription_data.get('metadata', {}),
                'original_segments_count': len(segments),
                'semantic_segments_count': len(filtered_segments),
                'semantic_segments': filtered_segments,
                'analysis_metrics': {
                    'total_original_duration': round(total_original_duration, 1),
                    'total_semantic_duration': round(total_semantic_duration, 1),
                    'coverage_percentage': round(coverage, 1),
                    'average_segment_duration': round(total_semantic_duration / len(filtered_segments),
                                                      1) if filtered_segments else 0
                },
                'analysis_settings': {
                    'min_duration': min_duration,
                    'max_duration': max_duration,
                    'max_gap': max_gap
                }
            }

            self.logger.info(f"Анализ завершен: {len(filtered_segments)} сегментов, покрытие: {coverage:.1f}%")
            return result

        except Exception as e:
            self.logger.error(f"Ошибка анализа: {e}")
            return None


    def save_analysis(self, analysis_result: Dict, output_path: str = None) -> str:
        if not output_path:
            video_name = analysis_result['metadata'].get('video_name', 'unknown')
            output_path = os.path.join(
                self.config.OUTPUT_TRANSCRIPT_DIR,
                f"{video_name}_analysis.json"
            )

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2)

        self.logger.info(f"Анализ сохранен: {output_path}")
        return output_path

