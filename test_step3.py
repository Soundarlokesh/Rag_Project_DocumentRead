from src.ingestion.loader import load_documents_from_folder
from src.chunking.chunker import chunk_documents
from src.embeddings.embedder import embed_chunks
from src.vectordb.vector_store import store_chunks
from src.retrieval.retriever import retrieve

# Full pipeline test
print("=== STEP 1: LOAD ===")
documents = load_documents_from_folder("data")

print("\n=== STEP 2: CHUNK ===")
chunks = chunk_documents(documents)

print("\n=== STEP 3: EMBED ===")
chunks = embed_chunks(chunks)

print("\n=== STEP 4: STORE IN CHROMADB ===")
store_chunks(chunks)

print("\n=== STEP 5: RETRIEVE ===")
query = "What is RAG?"
print(f"Query: {query}")
results = retrieve(query)

print("\nTop results:")
for i, r in enumerate(results):
    print(f"\n--- Result {i+1} ---")
    print(f"File: {r['filename']}")
    print(f"Distance: {r['distance']:.4f}")
    print(f"Content: {r['content'][:200]}")