def build_context(retrieved_chunks: list[dict]) -> str:
    context_parts = []
    for i, chunk in enumerate(retrieved_chunks):
        context_parts.append(f"[Source {i+1} - {chunk['filename']}]\n{chunk['content']}")
    return "\n\n".join(context_parts)