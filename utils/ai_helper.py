from google import genai
from config.settings import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

async def ask_ai(prompt: str) -> str:
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",  # или "gemini-1.5-flash"
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"⚠️ Ошибка ИИ: {e}"