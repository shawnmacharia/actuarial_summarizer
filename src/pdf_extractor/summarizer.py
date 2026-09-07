import json
import os
import sys
import re


from pydantic import ValidationError
from pdf_extractor.schema import FinancialMetrics

from .config import settings
from .extractor import clean_text, extract_text_from_pdf, get_relevant_chunks
from .prompt_engine import analyze_all_chunks, get_client, merge_results


def print_executive_summary(master: dict):
    print("\n" + "=" * 50)
    print("   FINANCIAL METRICS SUMMARY")
    print("=" * 50)
    for field in ("company_name", "reporting_year", "fiscal_period", "currency", "scale"):
        print(f"\n{field.replace('_', ' ').title() + ':':12}{master.get(field)}")
    print("\nKEY METRICS:")
    for key in ("revenue", "gross_profit", "operating_expenses", "ebitda", "net_income", "operating_margin", "net_margin"):
        value = master.get(key)
        print(f"   {key.replace('_', ' ').title().ljust(25)}{value if value is not None else 'Not found'}")
    meta = master.get("meta", {})
    print(f"\nChunks analyzed: {meta.get('chunks_analyzed')}")
    print(f"Model: {meta.get('model_used')}")


def run(pdf_path: str, output_path: str | None = None):
    output_path = output_path or os.path.join(settings.output_dir, "summary.json")
    print("\nStarting Financial Summarizer")
    print(f"Input:  {pdf_path}\nOutput: {output_path}\n")
    print("Step 1/4: Extracting text from PDF...")
    cleaned = clean_text(extract_text_from_pdf(pdf_path))
    print(f"Extracted {len(cleaned)} characters\n")
    print("Step 2/4: Selecting relevant chunks...")
    chunks = get_relevant_chunks(cleaned)
    print("\nStep 3/4: Analyzing with LLM...")
    all_results = analyze_all_chunks(get_client(), chunks)
    print("\nStep 4/4: Merging results...")
    master = merge_results(all_results, os.path.basename(pdf_path))
    if not master:
        print("No results generated")
        sys.exit(1)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as output_file:
        json.dump(master, output_file, indent=2)
    print(f"Saved to {output_path}")
    print_executive_summary(master)


if __name__ == "__main__":
    pdf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        settings.input_dir, settings.input_filename
    )
    output = sys.argv[2] if len(sys.argv) > 2 else None
    run(pdf, output)



def parse_and_validate(raw_llm_output: str) -> dict:
    """
    Transforms the raw LLM string into a validated Silver-layer dictionary.
    Enforces the Data Contract and cleans up markdown artifacts.
    """
    # 1. Strip out markdown code blocks if the LLM hallucinated them
    cleaned_output = raw_llm_output.strip()
    if cleaned_output.startswith("```json"):
        cleaned_output = cleaned_output[7:]
    if cleaned_output.startswith("```"):
        cleaned_output = cleaned_output[3:]
    if cleaned_output.endswith("```"):
        cleaned_output = cleaned_output[:-3]
        
    cleaned_output = cleaned_output.strip()

    # 2. Parse the string into a Python dictionary
    try:
        parsed_json = json.loads(cleaned_output)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to decode JSON from LLM output. Raw string:\n{cleaned_output}") from e

    # 3. Enforce the Silver Layer Data Contract
    try:
        # Pass the dictionary into our Pydantic model to trigger validation
        validated_data = FinancialMetrics(**parsed_json)
        
        # Return the validated, type-cast dictionary ready for the Gold layer
        return validated_data.model_dump()
        
    except ValidationError as e:
        raise ValueError(f"Data failed Silver-layer contract validation:\n{e.errors()}") from e