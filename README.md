# Video Cutter AI - Автоматическая нарезка видео с AI-анализом

🚀 **Умная система для автоматической нарезки видео на виральные сегменты с генерацией кликбейтных заголовков**


##АР

video_cutter/
├── src/
│   ├── video_processor/
│   │   ├── __init__.py
│   │   ├── audio_extractor.py
│   │   ├── transcriber.py
│   │   ├── segment_analyzer.py
│   │   ├── prompts.py
│   │   ├── ai_analyzer.py
│   │   ├── video_cutter.py
│   │   ├── video_processor.py
│   │   └── utils.py
│   ├── n8n_integration.py
│   ├── social_uploader.py
├── config.py
├── input_videos/
├── temp_audio/
├── output_transcripts/
├── output_videos/
├── output_reports/
└── main.py


## 📋 Возможности

- **Автоматическая транскрипция** - преобразование аудио в текст с точными временными метками
- **Семантическая сегментация** - интеллектуальное разделение на смысловые блоки
- **AI-анализ контента** - определение типа, темы и эмоциональной окраски
- **Генерация кликбейтных заголовков** - создание виральных заголовков для соцсетей
- **Автоматическая нарезка видео** - точное вырезание сегментов с плавными переходами
- **Поддержка разных типов контента** - комедия, политика, общий


## 🚀 Быстрый старт

git clone

pip install -r requirements.txt

#Создайте .env и добавьте openai_api_key в .env
OPENAI_API_KEY=your_openai_api_key_here

Создайте директории в корневой папке (input_videos, temp_audio, output_transcripts, output_videos, output_reports)

#Поместите видеофайлы в директорию input_videos/
input_videos/

python main.py


## ⚙️ Настройки
В файле config.py

## 🛠️ Технологии
🎬 Video Processing: MoviePy, FFmpeg

🎙️ Transcription: OpenAI Whisper

🤖 AI Analysis: LangChain, OpenAI GPT

📊 Data Processing: NumPy, SciPy