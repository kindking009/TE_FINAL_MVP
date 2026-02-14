import json
import logging
from mistralai import Mistral
from backend.config import settings

logger = logging.getLogger(__name__)

class MistralAIClient:
    def __init__(self):
        if not settings.MISTRAL_API_KEY:
            logger.error("MISTRAL_API_KEY отсутствует в настройках")
            raise ValueError("MISTRAL_API_KEY missing!")

        # Используем официальный асинхронный клиент
        self.client = Mistral(api_key=settings.MISTRAL_API_KEY)
        # Модель Small — быстрая и дешевая для задач классификации текста
        self.model = "mistral-small-latest"

    async def analyze_candidate(self, vacancy_title: str, vacancy_desc: str, candidate_text: str):
        prompt = f"""
        Analyze resume for: "{vacancy_title}". Vacancy: {vacancy_desc}. Resume: {candidate_text}.
        Return ONLY valid JSON:
        {{
          "match_score": int (0-100), 
          "technical_score": int, 
          "soft_skills_score": int, 
          "reasoning": "professional feedback in Russian", 
          "missing_skills": ["skill1", "skill2"], 
          "red_flags": []
        }}
        """
        try:
            # Принудительный JSON режим
            response = await self.client.chat.complete_async(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a recruitment expert. Output ONLY valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            logger.error(f"Mistral Error: {str(e)}")
            return {"match_score": 0, "reasoning": f"Ошибка анализа Mistral: {str(e)}"}