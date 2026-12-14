
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found in .env file")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"


def generate_response(prompt):

    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            return response.text

        except Exception as error:
            error_message = str(error)

            # Retry only temporary server errors
            if "503" in error_message or "UNAVAILABLE" in error_message:
                if attempt < max_attempts - 1:
                    wait_time = 2 ** (attempt + 1)
                    print(f"Gemini temporarily unavailable. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                    continue

            return f"Gemini API Error: {error_message}"
