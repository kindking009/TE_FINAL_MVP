import json
import logging
import google.generativeai as genai
from typing import Dict, Any
from backend.config import settings
from backend.ai.prompts import PromptFactory

logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in environment")

        genai.configure(api_key=settings.GEMINI_API_KEY)
        # Используем новейшую модель Gemini 3 Flash
        self.model = genai.GenerativeModel('gemini-3-flash')

    async def analyze_candidate(self, vacancy_title: str, vacancy_desc: str, candidate_text: str) -> Dict[str, Any]:
        prompt = PromptFactory.create_analysis_prompt(vacancy_title, vacancy_desc, candidate_text)

        try:
            # Асинхронный вызов с принудительным JSON-режимом
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    response_mime_type="application/json"
                )
            )
            return self._clean_and_parse_json(response.text)

        except Exception as e:
            logger.error(f"Gemini API Error: {str(e)}")
            # Заглушка, чтобы не ломать очередь обработки
            return {
                "match_score": 0,
                "technical_score": 0,
                "soft_skills_score": 0,
                "reasoning": f"AI analysis failed: {str(e)}",
                "missing_skills": [],
                "red_flags": ["API_CONNECTION_ERROR"]
            }

    def _clean_and_parse_json(self, text: str) -> Dict[str, Any]:
        try:
            return json.loads(text.strip())
        except Exception:
            # Удаление markdown-тегов, если модель их добавила
            cleaned = text.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)