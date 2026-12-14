
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing from .env")

llm = ChatGroq(
    model=model,
    temperature=0,
    api_key=api_key,
)

response = llm.invoke(
    "You are RazorPilot, a payment operations AI assistant. "
    "Introduce yourself in two sentences."
)

print("\nRazorPilot AI Response:\n")
print(response.content)
