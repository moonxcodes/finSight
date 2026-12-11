"""The only file that talks to Gemini."""
import time

import numpy as np
from google import genai
from google.genai import errors, types

from app.config import EMBED_DIM, EMBED_MODEL

client = genai.Client()  # reads GEMINI_API_KEY (loaded by app.config)


def embed_texts(texts: list[str], task_type: str) -> list[list[float]]:
    """Embed a batch of texts. task_type: 'RETRIEVAL_DOCUMENT' or 'RETRIEVAL_QUERY'."""
    for attempt in range(6):
        try:
            result = client.models.embed_content(
                model=EMBED_MODEL,
                contents=texts,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=EMBED_DIM,
                ),
            )
            vectors = np.array([e.values for e in result.embeddings])
            vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
            return vectors.tolist()
        except errors.APIError as e:
            if e.code == 429:
                wait = 60  # per-minute quota: wait for the next minute
            else:
                wait = 2 ** attempt * 5  # other errors: 5s, 10s, 20s...
            print(f"  Gemini error ({e.code}). Waiting {wait}s and retrying...")
            time.sleep(wait)
    raise RuntimeError("Embedding failed after 6 attempts")