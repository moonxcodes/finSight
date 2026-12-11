"""Opens FinSight's ChromaDB collection (saved on disk in backend/chroma_db)."""
import chromadb

from app.config import CHROMA_DIR


def get_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(name="reports")