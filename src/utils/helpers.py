import logging
import os

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def log_query(question: str, answer: str):
    logging.info(f"QUESTION: {question}")
    logging.info(f"ANSWER: {answer}")
    logging.info("-" * 50)


def format_answer(question: str, answer: str, sources: list[dict]) -> dict:
    return {
        "question": question,
        "answer": answer,
        "sources": [s["filename"] for s in sources]
    }