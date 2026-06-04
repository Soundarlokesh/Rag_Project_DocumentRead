from src.ingestion.loader import load_documents_from_folder
from src.chunking.chunker import chunk_documents

# Load documents
print("=== LOADING DOCUMENTS ===")
documents = load_documents_from_folder("data")
print(f"Documents loaded: {len(documents)}")
for doc in documents:
    print(f"  - {doc['filename']} | chars: {len(doc['content'])}")

# Chunk documents
print("\n=== CHUNKING DOCUMENTS ===")
chunks = chunk_documents(documents)
print(f"\nFirst chunk preview:")
print(chunks[0]["content"])
print(f"\nChunk ID: {chunks[0]['chunk_id']}")