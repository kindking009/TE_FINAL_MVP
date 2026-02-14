import json
import logging
from openai import AsyncOpenAI
from backend.config import settings

logger = logging.getLogger(__name__)

class OpenAIClient:
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            logger.error("Критическая ошибка: OPENAI_API_KEY не найден в .env")
            raise ValueError("OPENAI_API_KEY missing in .env")

        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url="https://openrouter.ai/api/v1"
        )

        # МЕНЯЕМ МОДЕЛЬ: Gemma 3 27B сейчас стабильнее для бесплатных запросов
        self.model = "google/gemma-3-27b-it:free"

    async def analyze_candidate(self, vacancy_title: str, vacancy_desc: str, candidate_text: str):
        prompt = f"""
        Ты — профессиональный HR-ассистент. Проанализируй резюме на соответствие вакансии.
        Вакансия: "{vacancy_title}"
        Описание: {vacancy_desc}
        Резюме: {candidate_text}

        Верни ответ СТРОГО в формате JSON:
        {{
          "match_score": int (0-100),
          "technical_score": int (0-100),
          "soft_skills_score": int (0-100),
          "reasoning": "краткое обоснование на русском языке",
          "missing_skills": ["список недостающих навыков"],
          "red_flags": ["критические замечания"]
        }}
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a recruitment expert. Output ONLY valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                extra_headers={
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "AI Resume Screening MVP",
                },
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content.strip()
            return json.loads(content)

        except Exception as e:
            logger.error(f"OpenRouter Analysis Error: {str(e)}")
            return {
                "match_score": 0,
                "reasoning": f"Ошибка сервиса (429/Busy): {str(e)}",
                "missing_skills": [],
                "red_flags": ["SERVICE_BUSY"]
            }