import asyncio
import json
import os
import sys

# 1. Автоматическая настройка путей
# Позволяет запускать скрипт из корня проекта, корректно находя пакет 'backend'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.ai.openai_client import OpenAIClient
from backend.config import settings

async def run_comprehensive_test():
    """
    Комплексный тест интеграции: проверяет конфиг, соединение и качество анализа.
    """
    print("🚀 ГЛОБАЛЬНАЯ ПРОВЕРКА СИСТЕМЫ: OpenRouter + AI Analysis")
    print("-" * 60)

    # 2. Проверка загрузки ключа из .env
    if not settings.OPENAI_API_KEY:
        print("❌ ОШИБКА: OPENAI_API_KEY не найден в .env. Проверь настройки!")
        return
    print(f"📡 API Ключ загружен успешно: {settings.OPENAI_API_KEY[:10]}***")

    try:
        # 3. Инициализация клиента (убедись, что в openai_client.py стоит модель gemma-3-27b)
        client = OpenAIClient()
        print(f"🤖 Тестируемая модель: {client.model}")
        print("⏳ Отправка запроса (Анализ тестового Junior Python резюме)...")

        # 4. Подготовка тестовых данных
        vacancy_title = "Junior Python Developer"
        vacancy_desc = "Requirements: Python, FastAPI, PostgreSQL, Asyncio. Experience with Git is a plus."
        candidate_text = "I am a beginner developer. I know Python basics and I have a small project on FastAPI with SQLite."

        # 5. Выполнение асинхронного анализа
        result = await client.analyze_candidate(vacancy_title, vacancy_desc, candidate_text)

        # 6. Анализ и вывод результата
        print("\n📊 ПОЛУЧЕННЫЙ JSON ОТВЕТ:")
        print(json.dumps(result, indent=2, ensure_ascii=False))

        # Проверка на наличие ошибок провайдера (например, 429)
        reasoning = result.get("reasoning", "")
        if "Ошибка" in reasoning or "Error" in reasoning:
            print("\n⚠️ СЕРВЕР ПЕРЕГРУЖЕН (429): Запрос дошел, но провайдер временно занят.")
            print(f"Диагноз из лога: {reasoning}")
            print("💡 Совет: Подожди 10-15 секунд и запусти тест снова.")
        elif result.get("match_score", 0) > 0:
            print(f"\n✅ ПОБЕДА! Интеграция полностью работоспособна.")
            print(f"Итоговый балл: {result['match_score']}%")
            print("Теперь можешь переходить в веб-интерфейс и запускать массовый скрининг!")
        else:
            print("\n🧐 ИИ вернул 0 баллов без явной ошибки. Проверь промпт в openai_client.py.")

    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКИЙ СБОЙ: {str(e)}")
        print("Проверь интернет-соединение или синтаксис в файле openai_client.py.")

if __name__ == "__main__":
    # Запуск асинхронного цикла
    asyncio.run(run_comprehensive_test())