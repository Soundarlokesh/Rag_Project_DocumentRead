import yaml


def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)


def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list[str]:
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - chunk_overlap

    return chunks


def chunk_documents(documents: list[dict]) -> list[dict]:
    config = load_config()
    chunk_size = config["chunking"]["chunk_size"]
    chunk_overlap = config["chunking"]["chunk_overlap"]

    all_chunks = []
    for doc in documents:
        chunks = chunk_text(doc["content"], chunk_size, chunk_overlap)
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "chunk_id": f"{doc['filename']}_chunk_{i}",
                "filename": doc["filename"],
                "content": chunk
            })

    print(f"Total chunks created: {len(all_chunks)}")
    return all_chunks