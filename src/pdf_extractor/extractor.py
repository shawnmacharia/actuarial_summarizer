import re

import fitz

import requests
import json
from pdf_extractor.config import settings
from .logger import get_logger


log = get_logger("pdf_extractor.extractor")


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract raw text from all pages of a PDF."""
    try:
        doc = fitz.open(pdf_path)
    except Exception as exc:
        raise FileNotFoundError(f"Could not open PDF: {exc}") from exc

    full_text = ""
    for page_num, page in enumerate(doc):
        text = page.get_text()
        full_text += f"\n--- PAGE {page_num + 1} ---\n{text}"

    doc.close()

    if not full_text.strip():
        raise ValueError("PDF appears to be empty or unreadable")

    return full_text


def clean_text(raw_text: str) -> str:
    """Remove noise from extracted PDF text."""
    text = re.sub(r"--- PAGE \d+ ---", "", raw_text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    text = text.replace("\x0c", "")
    return text.strip()


def chunk_text(text: str, chunk_size: int = 6000, overlap: int = 200) -> list[str]:
    """Split text into overlapping chunks."""
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def get_relevant_chunks(text: str, max_chunks: int = 15) -> list[str]:
    """Score chunks by financial keyword density and return the top chunks."""
    financial_keywords = [
        "revenue", "gross profit", "operating expenses", "ebitda",
        "net income", "margin", "loss ratio", "combined ratio", "reserve",
        "premium", "claims", "incurred", "paid", "development",
    ]

    raw_chunks = chunk_text(text)
    log.info("Total chunks: %d", len(raw_chunks))

    scored = []
    for index, chunk in enumerate(raw_chunks):
        chunk_lower = chunk.lower()
        score = sum(chunk_lower.count(keyword) for keyword in financial_keywords)
        scored.append((score, index, chunk))

    scored.sort(reverse=True)
    top_chunks = scored[:max_chunks]
    top_chunks.sort(key=lambda item: item[1])

    log.info("Selected top %d relevant chunks", len(top_chunks))
    return [chunk for _, _, chunk in top_chunks]


def call_local_llm(prompt: str) -> str:
    """
    Executes the prompt against the local Ollama instance.
    Returns the raw string output from the LLM.
    """
    payload = {
        "model": settings.model_name,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": settings.temperature  # 0.0 for deterministic extraction
        }
    }
    
    try:
        response = requests.post(settings.ollama_url, json=payload, timeout=120)
        response.raise_for_status()
        
        # Extract the text response from Ollama's JSON wrapper
        result = response.json()
        return result.get("response", "")
        
    except requests.exceptions.ConnectionError:
        raise ConnectionError(
            f"Could not connect to Ollama at {settings.ollama_url}. "
            "Please ensure the Ollama application is running."
        )
    except Exception as e:
        raise RuntimeError(f"LLM execution failed: {str(e)}")