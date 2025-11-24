from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel
from typing import List, Dict


class SegmentAnalysis(BaseModel):
    content_type: str
    main_topic: str
    key_points: List[str]
    emotional_tone: str
    is_highlight: bool
    summary: str


class PoliticalAnalysis(BaseModel):
    main_thesis: str
    supporting_points: List[str]
    ideology: str
    emotional_tone: str
    target_audience: str
    controversy_level: str  # low/medium/high


ANALYSIS_FIELD_MAPPING = {
    "general": {
        'content_type': 'content_type',
        'main_topic': 'main_topic',
        'key_points': 'key_points',
        'emotional_tone': 'emotional_tone'
    },
    "comedy": {
        'humor_type': 'humor_type',
        'main_topic': 'main_topic',
        'key_punchlines': 'key_punchlines',
        'comedy_level': 'comedy_level'
    },
    "political": {
        'main_thesis': 'main_thesis',
        'ideology': 'ideology',
        'supporting_points': 'supporting_points',
        'controversy_level': 'controversy_level'
    }
}

def get_analysis_field_mapping(content_type: str = "general") -> Dict[str, str]:
    """Возвращает mapping полей для указанного типа контента"""

    return ANALYSIS_FIELD_MAPPING.get(content_type, ANALYSIS_FIELD_MAPPING["general"])


def get_analysis_prompt(content_type: str = "general") -> ChatPromptTemplate:
    """Возвращает промпты для разных типов контента. Используется для сегментации"""

    prompts = {
        "general": ChatPromptTemplate.from_messages([
            ("system", """Ты - эксперт по анализу видео контента. Анализируй текстовые сегменты и определяй:
1. Тип контента (шутка, монолог, диалог, объяснение, история)
2. Основную тему/тематику  
3. Ключевые моменты
4. Эмоциональную окраску

Будь точным и конкретным. Отвечай в формате JSON."""),
            ("human", """Проанализируй сегмент видео:

{segment_text}

{context}

Формат JSON:
{{
    "content_type": "тип контента",
    "main_topic": "основная тема", 
    "key_points": ["пункт1", "пункт2"],
    "emotional_tone": "эмоциональная окраска", 
    "is_highlight": true/false,
    "summary": "краткое описание"
}}""")
        ]),

        "comedy": ChatPromptTemplate.from_messages([
            ("system", """Ты - эксперт по юмору и стендап комедии. Анализируй юмористические сегменты и определяй:
1. Тип юмора (анекдот, ирония, сарказм, абсурд, наблюдение)
2. Основную тему шутки
3. Структуру шутки (setup -> punchline)
4. Уровень комедийности (1-10)
5. Целевую аудиторию

Отвечай в формате JSON."""),
            ("human", """Проанализируй юмористический сегмент:

{segment_text}

Формат JSON:
{{
    "humor_type": "тип юмора",
    "main_topic": "тема шутки", 
    "joke_structure": "структура шутки",
    "comedy_level": 7,
    "target_audience": "аудитория",
    "key_punchlines": ["панчлайн1", "панчлайн2"],
    "summary": "суть шутки"
}}""")
        ]),

        "political": ChatPromptTemplate.from_messages([
            ("system", """Ты - эксперт по политическому анализу. Анализируй политические высказывания и определяй:
1. Основной тезис/позицию
2. Идеологическую направленность 
3. Ключевые аргументы
4. Эмоциональную окраску
5. Целевую аудиторию
6. Уровень противоречивости

Отвечай в формате JSON."""),
            ("human", """Проанализируй политическое высказывание:

{segment_text}

Формат JSON:
{{
    "main_thesis": "основной тезис",
    "ideology": "идеология",
    "supporting_points": ["аргумент1", "аргумент2"],
    "emotional_tone": "эмоциональная окраска",
    "target_audience": "целевая аудитория", 
    "controversy_level": "уровень противоречивости",
    "summary": "краткое изложение позиции"
}}""")
        ])
    }
    return prompts.get(content_type, prompts["general"])


def get_title_prompt(content_type: str = "general") -> ChatPromptTemplate:
    """Возвращает промпты для разных типов контента. Используется для создания тайтлов"""

    prompts = {
        "general": ChatPromptTemplate.from_messages([
            ("system", """Ты - эксперт по виральному контенту. Создавай кликбейтные заголовки:

Правила:
1. Короткие и цепляющие (5-8 слов) 
2. Создают curiosity gap (интригу)
3. Используют эмоциональные триггеры
4. Подходят для YouTube Shorts/TikTok
5. Соответствуют содержанию"""),
            ("human", """Создай {count} заголовков для:

СОДЕРЖАНИЕ: {segment_text}

АНАЛИЗ:
- Тип: {content_type}
- Тема: {main_topic} 
- Ключевые моменты: {key_points}
- Эмоции: {emotional_tone}

Верни JSON массив: ["заголовок1", "заголовок2", "заголовок3"]""")
        ]),

        "comedy": ChatPromptTemplate.from_messages([
            ("system", """Ты - эксперт по виральным комедийным заголовкам. Создавай смешные и интригующие заголовки:

Правила:
1. Используй юмор и неожиданность
2. Создавай интригу вокруг панчлайна
3. Подчеркивай комедийный аспект
4. Короткие и запоминающиеся"""),
            ("human", """Создай {count} комедийных заголовков для шутки:

ШУТКА: {segment_text}

АНАЛИЗ: 
- Тип юмора: {humor_type}
- Тема: {main_topic}
- Панчлайны: {key_punchlines}
- Уровень комедийности: {comedy_level}

Верни JSON массив заголовков""")
        ]),

        "political": ChatPromptTemplate.from_messages([
            ("system", """Ты - эксперт по политическим заголовкам. Создавай провокационные и информативные заголовки:

Правила:
1. Подчеркивай основной тезис
2. Создавай дискуссию
3. Будь информативным, но интригующим
4. Учитывай идеологический контекст"""),
            ("human", """Создай {count} политических заголовков для:

ВЫСКАЗЫВАНИЕ: {segment_text}

АНАЛИЗ:
- Основной тезис: {main_thesis} 
- Идеология: {ideology}
- Ключевые аргументы: {supporting_points}
- Противоречивость: {controversy_level}

Верни JSON массив заголовков""")
        ])
    }
    return prompts.get(content_type, prompts["general"])