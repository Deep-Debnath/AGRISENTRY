
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables first
load_dotenv()

# Check API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your backend/.env file."
    )

# Create Gemini client
client = genai.Client(api_key=api_key)


def create_embeddings(chunks):
    texts = [chunk["text"] for chunk in chunks]

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts
    )

    embeddings = [
        embedding.values
        for embedding in response.embeddings
    ]

    return embeddings
