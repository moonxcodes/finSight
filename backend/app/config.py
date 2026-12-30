"""All FinSight settings in one place."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # puts GEMINI_API_KEY from .env into the environment

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BACKEND_DIR / "data" / "reports"
CHROMA_DIR = BACKEND_DIR / "chroma_db"

# Embeddings
EMBED_MODEL = "gemini-embedding-001"
EMBED_DIM = 768          # vector length; smaller = less storage, little quality loss
EMBED_BATCH_SIZE = 20             # chunks per request (~6,000 tokens)
EMBED_TOKENS_PER_MINUTE = 25000   # stay safely under the free tier's 30,000
# Chunking
CHUNK_SIZE = 1200        # max characters per chunk
CHUNK_OVERLAP = 150      # characters repeated between neighbouring chunks

# Answer generation
LLM_MODEL = "gemini-3.5-flash-lite"  # faster and less crowded; plenty for 5 short excerpts
TOP_K = 5                       # how many chunks to give the LLM per question

# Day 7: True = LangGraph agent with tools, False = fixed retrieve -> answer pipeline
USE_AGENT = True

# Frontend origins allowed to call the API (browsers enforce this via CORS).
# On Render, set FRONTEND_ORIGINS to your Vercel URL (comma-separated if several).
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    if origin.strip()
]