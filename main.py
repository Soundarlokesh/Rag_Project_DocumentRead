# import uvicorn
# from fastapi import FastAPI
# from src.api.routes import router

# app = FastAPI(
#     title="RAG API",
#     description="Retrieval Augmented Generation API using Groq + ChromaDB",
#     version="1.0.0"
# )

# app.include_router(router, prefix="/api/v1")


# if __name__ == "__main__":
#     uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
# adding second comment to test the commit
# this is the main entry point for the API.
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router

app = FastAPI(
    title="RAG API",
    description="Retrieval Augmented Generation API using Groq + ChromaDB",
    version="1.0.0"
)

# CORS - allows browser to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)