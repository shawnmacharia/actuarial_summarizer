import fitz
import re


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract raw text from all pages of a PDF."""
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        raise FileNotFoundError(f"Could not open PDF: {e}")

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
    text = re.sub(r'--- PAGE \d+ ---', '', raw_text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    text = text.replace('\x0c', '')
    return text.strip()


def chunk_text(text: str, chunk_size: int = 6000, overlap: int = 200) -> list:
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def get_relevant_chunks(text: str, max_chunks: int = 15) -> list:
    """Score chunks by actuarial keyword density, return top N."""
    actuarial_keywords = [
        'loss ratio', 'combined ratio', 'reserve',
        'premium', 'claims', 'incurred', 'paid',
        'development', 'triangle', 'ultimate',
        'expense', 'underwriting', 'liability'
    ]

    raw_chunks = chunk_text(text)
    print(f"Total chunks: {len(raw_chunks)}")

    scored = []
    for i, chunk in enumerate(raw_chunks):
        chunk_lower = chunk.lower()
        score = sum(chunk_lower.count(kw) for kw in actuarial_keywords)
        scored.append((score, i, chunk))

    scored.sort(reverse=True)
    top_chunks = scored[:max_chunks]
    top_chunks.sort(key=lambda x: x[1])

    print(f"Selected top {len(top_chunks)} relevant chunks")
    return [chunk for _, _, chunk in top_chunks]
