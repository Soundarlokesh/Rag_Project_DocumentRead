import chromadb
import yaml
import os


def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)


def get_chroma_client():
    config = load_config()
    persist_dir = config["vectordb"]["persist_directory"]
    os.makedirs(persist_dir, exist_ok=True)
    client = chromadb.PersistentClient(path=persist_dir)
    return client


def get_or_create_collection():
    config = load_config()
    client = get_chroma_client()
    collection_name = config["vectordb"]["collection_name"]
    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )
    return collection


def store_chunks(chunks: list[dict]):
    collection = get_or_create_collection()

    ids = [chunk["chunk_id"] for chunk in chunks]
    embeddings = [chunk["embedding"] for chunk in chunks]
    documents = [chunk["content"] for chunk in chunks]
    metadatas = [{"filename": chunk["filename"]} for chunk in chunks]

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )
    print(f"Stored {len(chunks)} chunks in ChromaDB.")


def query_collection(query_embedding: list[float], n_results: int = 3) -> list[dict]:
    collection = get_or_create_collection()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )

    output = []
    for i in range(len(results["documents"][0])):
        output.append({
            "content": results["documents"][0][i],
            "filename": results["metadatas"][0][i]["filename"],
            "distance": results["distances"][0][i]
        })

    return output