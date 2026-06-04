import os
from pathlib import Path


def load_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def load_pdf(file_path: str) -> str:
    from pypdf import PdfReader
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def load_document(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()

    if ext == ".txt":
        return load_txt(file_path)
    elif ext == ".pdf":
        return load_pdf(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def load_documents_from_folder(folder_path: str) -> list[dict]:
    documents = []
    for file in Path(folder_path).iterdir():
        if file.suffix.lower() in [".txt", ".pdf"]:
            print(f"Loading: {file.name}")
            text = load_document(str(file))
            documents.append({
                "filename": file.name,
                "content": text
            })
    return documents