
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

response = requests.get(
    "https://api.groq.com/openai/v1/models",
    headers={"Authorization": f"Bearer {api_key}"},
    timeout=20,
)

response.raise_for_status()

models = response.json()["data"]

print("\nAvailable Groq models:\n")

for model in models:
    print(model["id"])
