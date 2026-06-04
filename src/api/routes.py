from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from src.retrieval.retriever import retrieve
from src.llm.llm_client import generate_answer
from src.prompts.prompt_templates import build_context
from src.utils.helpers import log_query, format_answer
import shutil
import os

router = APIRouter()

UPLOAD_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class QueryRequest(BaseModel):
    question: str
    n_results: int = 3


class IngestRequest(BaseModel):
    data_folder: str = "data"


@router.get("/health")
def health_check():
    return {"status": "ok", "message": "RAG API is running"}


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # Only allow PDF and TXT
        allowed = [".pdf", ".txt"]
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Only PDF and TXT files allowed. Got: {ext}"
            )

        # Save file to data folder
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # Auto ingest the uploaded file
        from src.ingestion.loader import load_document
        from src.chunking.chunker import chunk_text
        from src.embeddings.embedder import get_embedding_model
        from src.vectordb.vector_store import get_or_create_collection

        # Load and chunk
        content = load_document(file_path)
        from src.chunking.chunker import load_config
        config = load_config()
        chunks_text = chunk_text(
            content,
            config["chunking"]["chunk_size"],
            config["chunking"]["chunk_overlap"]
        )

        # Embed
        model = get_embedding_model()
        embeddings = model.encode(chunks_text).tolist()

        # Store
        collection = get_or_create_collection()
        ids = [f"{file.filename}_chunk_{i}" for i in range(len(chunks_text))]
        metadatas = [{"filename": file.filename} for _ in chunks_text]

        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=chunks_text,
            metadatas=metadatas
        )

        return {
            "status": "success",
            "filename": file.filename,
            "chunks_stored": len(chunks_text)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ask")
def ask_question(request: QueryRequest):
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")

        results = retrieve(request.question, n_results=request.n_results)

        if not results:
            raise HTTPException(status_code=404, detail="No relevant documents found")

        context = build_context(results)
        answer = generate_answer(request.question, context)
        log_query(request.question, answer)
        response = format_answer(request.question, answer, results)

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest")
def ingest_documents(request: IngestRequest):
    try:
        from src.ingestion.loader import load_documents_from_folder
        from src.chunking.chunker import chunk_documents
        from src.embeddings.embedder import embed_chunks
        from src.vectordb.vector_store import store_chunks

        documents = load_documents_from_folder(request.data_folder)
        if not documents:
            raise HTTPException(status_code=404, detail="No documents found in folder")

        chunks = chunk_documents(documents)
        chunks = embed_chunks(chunks)
        store_chunks(chunks)

        return {
            "status": "success",
            "documents_loaded": len(documents),
            "chunks_stored": len(chunks)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/collection/info")
def collection_info():
    try:
        from src.vectordb.vector_store import get_or_create_collection
        collection = get_or_create_collection()
        return {
            "collection_name": collection.name,
            "total_chunks": collection.count()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
def list_documents():
    try:
        files = []
        for f in os.listdir(UPLOAD_DIR):
            if f.endswith((".pdf", ".txt")):
                path = os.path.join(UPLOAD_DIR, f)
                files.append({
                    "filename": f,
                    "size_kb": round(os.path.getsize(path) / 1024, 1)
                })
        return {"documents": files, "total": len(files)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))