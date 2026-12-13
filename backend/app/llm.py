"""The only file that talks to Gemini."""
import time

import numpy as np
from google import genai
from google.genai import errors, types

from app.config import EMBED_DIM, EMBED_MODEL, LLM_MODEL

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
        except Exception as e:
            code = getattr(e, "code", None) or getattr(e, "status_code", None)
            wait = 60 if code == 429 else 2 ** attempt * 10  # 10s, 20s, 40s...
            print(f"  Gemini error ({type(e).__name__}, {code}): {str(e)[:200]}")
            print(f"  Waiting {wait}s and retrying...")
            time.sleep(wait)
    raise RuntimeError("Embedding failed after 6 attempts")

NOT_FOUND = "I couldn't find this in the reports."

PROMPT = """You are FinSight, an assistant that answers questions about company annual reports.

Rules:
1. Answer ONLY using the numbered excerpts below. Never use outside knowledge.
2. After every fact, cite the excerpt it came from, like [1] or [2][3].
3. Keep units exactly as written (for example "₹ crore").
4. If the excerpts do not contain the answer, reply with exactly: {not_found}
5. Be concise: 1-4 sentences.
6. Annual reports contain both standalone and consolidated statements. Unless the question says "standalone", use the consolidated figures and say "consolidated" in your answer.

Excerpts:
{excerpts}

Question: {question}
Answer:"""


def generate_answer(question: str, chunks: list[dict]) -> str:
    """Ask Gemini to answer the question from the given chunks only."""
    excerpts = "\n\n".join(
        f"[{i}] ({c['doc_id']}, page {c['page']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )
    prompt = PROMPT.format(not_found=NOT_FOUND, excerpts=excerpts, question=question)

    for attempt in range(4):
        try:
            response = client.interactions.create(model=LLM_MODEL, input=prompt)
            return response.output_text.strip()
        except errors.APIError as e:
            wait = 60 if e.code == 429 else 2 ** attempt * 5
            print(f"  Gemini error ({e.code}): {e.message[:300]}")
            print(f"  Waiting {wait}s and retrying...")
            time.sleep(wait)
    raise RuntimeError("Answer generation failed after 4 attempts")