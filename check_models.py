import os
from groq import Groq
from dotenv import load_dotenv

# .env file se tumhari GROQ_API_KEY uthayega
load_dotenv()

# Groq client start karo
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Live models ki list fetch karo
models = client.models.list()

print("--- CURRENT LIVE GROQ MODELS ---")
for m in models.data:
    print(m.id)