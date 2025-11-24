import logging
import json
import re
from typing import Dict, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from config import Config
from .prompts import get_analysis_prompt, get_title_prompt, get_analysis_field_mapping


class AIAnalyzer:
    """
    AI анализатор для смысловой сегментации и генерации заголовков
    """

    def __init__(self, model_name: str = None, content_type: str = "general"):
        self.logger = logging.getLogger(__name__)
        self.config = Config()
        self.model_name = model_name or self.config.AI_MODEL
        self.content_type = content_type

        self.llm = self._initialize_llm()


    def _initialize_llm(self) -> ChatOpenAI:
        """Инициализирует языковую модель"""

        try:
            if not self.config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not found in environment variables")

            llm = ChatOpenAI(
                model=self.model_name,
                api_key=self.config.OPENAI_API_KEY,
                temperature=0.7,
                max_tokens=1000
            )

            self.logger.info(f"AI модель инициализирована: {self.model_name} для типа контента: {self.content_type}")
            return llm

        except Exception as e:
            self.logger.error(f"Ошибка инициализации AI модели: {e}")
            raise


    def analyze_segment_content(self, segment_text: str, context: str = "") -> Dict:
        """
        Анализирует содержание сегмента
        """

        try:
            prompt = get_analysis_prompt(self.content_type)

            formatted_prompt = prompt.format_messages(
                segment_text=segment_text,
                context=f"Контекст: {context}" if context else ""
            )

            response = self.llm.invoke(formatted_prompt)
            analysis_data = self._parse_json_response(response.content)

            validated_analysis = self._validate_analysis_basic(analysis_data)

            self.logger.debug(f"AI анализ завершен для сегмента")
            return validated_analysis

        except Exception as e:
            self.logger.error(f"Ошибка AI анализа: {e}")
            return self._get_default_analysis()


    def generate_clickbait_titles(self, segment_text: str, analysis: Dict, count: int = 3) -> List[str]:
        """
        Генерирует кликбейтные заголовки для сегмента
        """

        try:
            prompt = get_title_prompt(self.content_type)

            formatted_prompt = prompt.format_messages(
                count=count,
                segment_text=segment_text,
                **self._extract_prompt_data(analysis)
            )

            response = self.llm.invoke(formatted_prompt)
            titles = self._parse_json_response(response.content)

            if isinstance(titles, list):
                self.logger.info(f"Сгенерировано {len(titles)} заголовков")
                return titles
            else:
                self.logger.warning("Неверный формат заголовков от AI")
                return self._get_default_titles()

        except Exception as e:
            self.logger.error(f"Ошибка генерации заголовков: {e}")
            return self._get_default_titles()


    def _extract_prompt_data(self, analysis: Dict) -> Dict:
        """ Получаем mapping """

        mapping = get_analysis_field_mapping(self.content_type)

        prompt_data = {}
        for prompt_field, analysis_field in mapping.items():
            value = analysis.get(analysis_field, 'unknown')

            if isinstance(value, list):
                prompt_data[prompt_field] = ', '.join(value)
            else:
                prompt_data[prompt_field] = str(value)  # На всякий случай в строку

        return prompt_data


    def _validate_analysis_basic(self, analysis_data: Dict) -> Dict:
        """ Валидация """
        try:
            if not isinstance(analysis_data, dict):
                return self._get_default_analysis()

            if 'summary' not in analysis_data:
                analysis_data['summary'] = "Не удалось сгенерировать описание"

            for key, value in analysis_data.items():
                if key.endswith(('_points', '_punchlines')) and not isinstance(value, list):
                    if isinstance(value, str):
                        analysis_data[key] = [item.strip() for item in value.split(',') if item.strip()]
                    else:
                        analysis_data[key] = []

            return analysis_data

        except Exception as e:
            self.logger.warning(f"Ошибка валидации анализа: {e}")
            return self._get_default_analysis()


    def _get_default_analysis(self) -> Dict:
        """Упрощенный дефолтный анализ"""

        return {
            "error": True,
            "summary": "Не удалось проанализировать контент",
            "content_type": "unknown"
        }


    def _get_default_titles(self) -> List[str]:
        """Универсальные дефолтные заголовки"""

        return ["Интересный момент", "Смотрите до конца", "Удивительный поворот"]


    def analyze_and_enrich_segments(self, segments: List[Dict]) -> List[Dict]:
        """
        Анализирует и обогащает сегменты AI-информацией
        """

        enriched_segments = []
        self.logger.info(f"Начинаем AI анализ {len(segments)} сегментов для типа: {self.content_type}...")

        for i, segment in enumerate(segments):
            self.logger.info(f"AI анализ сегмента {i + 1}/{len(segments)}...")

            try:
                analysis = self.analyze_segment_content(segment['text'])
                titles = self.generate_clickbait_titles(segment['text'], analysis)

                enriched_segment = segment.copy()
                enriched_segment.update({
                    'ai_analysis': analysis,
                    'clickbait_titles': titles,
                    'recommended_title': titles[0] if titles else "Интересный момент",
                    'content_type_used': self.content_type
                })

                enriched_segments.append(enriched_segment)
                self.logger.info(f"✓ Сегмент {i + 1} обогащен")

            except Exception as e:
                self.logger.error(f"✗ Ошибка анализа сегмента {i + 1}: {e}")
                enriched_segment = segment.copy()
                enriched_segment.update({
                    'ai_analysis': self._get_default_analysis(),
                    'clickbait_titles': self._get_default_titles(),
                    'recommended_title': "Интересный момент",
                    'content_type_used': self.content_type
                })
                enriched_segments.append(enriched_segment)

        self.logger.info(f"AI анализ завершен: {len(enriched_segments)} сегментов обогащено")
        return enriched_segments


    def _parse_json_response(self, response_text: str):
        """Парсит JSON ответ от AI"""

        try:
            cleaned_text = response_text.strip()

            # Убираем markdown кодовые блоки если есть
            if cleaned_text.startswith('```json'):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.startswith('```'):
                cleaned_text = cleaned_text[3:]
            if cleaned_text.endswith('```'):
                cleaned_text = cleaned_text[:-3]

            return json.loads(cleaned_text)

        except json.JSONDecodeError as e:
            self.logger.warning(f"Не удалось распарсить JSON ответ: {e}")

            json_match = re.search(r'\{[^{}]*\{[^{}]*\}[^{}]*\}|\{[^{}]*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass

            return {}