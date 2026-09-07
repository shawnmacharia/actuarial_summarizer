from pathlib import Path

from pdf_extractor.config import settings
from pdf_extractor.extractor import clean_text, extract_text_from_pdf
from pdf_extractor.prompt_engine import (
    analyze_chunk,
    get_client,
    parse_json_safely,
)
from pdf_extractor.sink import save_to_jsonl, save_to_sqlite


INPUT_PDF = Path(settings.input_dir) / settings.input_filename

def main():
    print("1. Ingesting Bronze Data...")
    raw_text = clean_text(extract_text_from_pdf(str(INPUT_PDF)))
    print(f"   Extracted {len(raw_text)} characters from {INPUT_PDF}")

    print("2. Executing Local LLM (this may take a minute)...")
    raw_response = analyze_chunk(get_client(), raw_text, 1)

    print("3. Validating Silver Data...")
    silver_data = parse_json_safely(raw_response)
    if silver_data is None:
        raise ValueError("The local model returned no valid FinancialMetrics JSON")

    print("4. Loading to Gold Layer (Persistence)...")
    jsonl_path = save_to_jsonl(silver_data)
    db_path = save_to_sqlite(silver_data)

    print("\nPipeline Complete!")
    print(f" - JSONL saved to: {jsonl_path}")
    print(f" - SQLite DB saved to: {db_path}")

if __name__ == "__main__":
    main()