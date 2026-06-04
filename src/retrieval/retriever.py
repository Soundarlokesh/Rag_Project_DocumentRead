from src.embeddings.embedder import get_embedding_model
from src.vectordb.vector_store import query_collection


def retrieve(query: str, n_results: int = 3) -> list[dict]:
    model = get_embedding_model()
    query_embedding = model.encode(query).tolist()
    results = query_collection(query_embedding, n_results)
    return results