"""Quick check: which pages does the search return for a few questions?"""
from app.llm import embed_texts
from app.store import get_collection

col = get_collection()
print("Chunks stored:", col.count())

for question in ["What was Infosys's profit for the year in FY25?",
                 "What are Infosys's lease liabilities?",
                 "How many employees does Infosys have?"]:
    q = embed_texts([question], "RETRIEVAL_QUERY")[0]
    res = col.query(query_embeddings=[q], n_results=5)
    print("\n", question)
    for meta, doc in zip(res["metadatas"][0], res["documents"][0]):
        print("   page", meta["page"], "|", doc[:100].replace("\n", " "))