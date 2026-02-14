import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

def test_stable_model():
    api_key = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    # Используем имя из твоего подтвержденного списка
    # 'gemini-flash-latest' — самый надежный вариант
    selected_model = 'gemini-flash-latest'

    print(f"⏳ Проверка модели {selected_model}...")

    try:
        response = client.models.generate_content(
            model=selected_model,
            contents="Напиши только одно слово: РОБИТ"
        )
        print(f"✅ Ответ от ИИ: {response.text.strip()}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("\nЕсли видишь 429 (Resource Exhausted) с 'limit: 0':")
        print("Это значит, что Google ограничил этот ключ для данного региона или модели.")
        print("Попробуй включить VPN (США/Европа) и запустить снова.")

if __name__ == "__main__":
    test_stable_model()