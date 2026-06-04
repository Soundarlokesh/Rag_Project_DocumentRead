from sentence_transformers import SentenceTransformer
import yaml


def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)


def get_embedding_model():
    config = load_config()
    model_name = config["embeddings"]["model"]
    print(f"Loading embedding model: {model_name}")
    model = SentenceTransformer(model_name)
    return model


def embed_chunks(chunks: list[dict]) -> list[dict]:
    model = get_embedding_model()
    texts = [chunk["content"] for chunk in chunks]

    print(f"Embedding {len(texts)} chunks...")
    embeddings = model.encode(texts, show_progress_bar=True)

    for i, chunk in enumerate(chunks):
        chunk["embedding"] = embeddings[i].tolist()

    print("Embedding complete.")
    return chunks