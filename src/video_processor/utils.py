import os
import logging
from typing import List


def get_video_files(input_dir: str) -> List[str]:
    """Получить все видеофайлы из входного каталога"""

    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm']
    video_files = []

    if not os.path.exists(input_dir):
        logging.error(f"Input directory does not exist: {input_dir}")
        return video_files

    for file in os.listdir(input_dir):
        file_path = os.path.join(input_dir, file)
        if os.path.isfile(file_path) and any(file.lower().endswith(ext) for ext in video_extensions):
            video_files.append(file_path)

    logging.info(f"Found {len(video_files)} video files in {input_dir}")
    return video_files


def clean_filename(filename: str) -> str:
    """Очистка имя файла"""

    name = os.path.splitext(os.path.basename(filename))[0]
    cleaned = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    return cleaned.replace(' ', '_')