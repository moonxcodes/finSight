from dotenv import load_dotenv
from google import genai

load_dotenv()            # reads GEMINI_API_KEY from .env
client = genai.Client()  # picks the key up automatically

response = client.interactions.create(
    model="gemini-3.8-flash",
    input="In one sentence, what is a company's net profit margin?",
)
print(response.output_text)