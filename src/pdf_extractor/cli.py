import argparse
import pathlib
import sys

from .extractor import clean_text, extract_text_from_pdf
from .logger import get_logger
from .prompt_engine import analyze_chunk, get_client, parse_json_safely
from .sink import save_to_jsonl, save_to_sqlite


log = get_logger("Pipeline CLI")


def main() -> int:
    """Run the Bronze-to-Gold PDF extraction pipeline."""
    parser = argparse.ArgumentParser(
        description="Extract financial metrics from a PDF into Gold storage."
    )
    parser.add_argument("pdf", type=pathlib.Path, help="Path to the input PDF file")
    args = parser.parse_args()

    try:
        log.info("Initializing pipeline for target file: %s", args.pdf)

        log.info("Bronze Stage: extracting PDF text")
        raw_text = clean_text(extract_text_from_pdf(str(args.pdf)))
        log.info("Bronze Stage: ingested %d characters", len(raw_text))

        log.info("Silver Stage: querying local Ollama model")
        raw_response = analyze_chunk(get_client(), raw_text, 1)
        silver_data = parse_json_safely(raw_response)
        if silver_data is None:
            raise ValueError("The model returned no valid FinancialMetrics JSON")
        log.info("Silver Stage: data contract validated successfully")

        jsonl_path = save_to_jsonl(silver_data)
        db_path = save_to_sqlite(silver_data)
        log.info("Gold Stage: record loaded into storage")
        log.info("JSONL: %s", jsonl_path)
        log.info("SQLite: %s", db_path)
        log.info("Pipeline finished successfully")
        return 0

    except Exception as exc:
        log.error("Pipeline execution failed: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
