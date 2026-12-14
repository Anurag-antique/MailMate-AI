
from ai_engine.gemini_client import generate_response

prompt = "Explain artificial intelligence in three simple sentences."

answer = generate_response(prompt)

print("\nGemini Response:\n")
print(answer)
