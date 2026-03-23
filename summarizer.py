# -*- coding: utf-8 -*-
import json
import os
import sys
from extractor import extract_text_from_pdf, clean_text, get_relevant_chunks
from prompt_engine import get_client, analyze_all_chunks, merge_results


def print_executive_summary(master: dict):
    print("\n" + "=" * 50)
    print("   ACTUARIAL REPORT SUMMARY")
    print("=" * 50)
    print("\nDocument:   " + str(master.get('document_type')))
    print("Period:     " + str(master.get('reporting_period')))
    print("Confidence: " + str(master.get('confidence_level')))

    print("\nKEY METRICS:")
    for key, value in master.get("key_metrics", {}).items():
        label = key.replace("_", " ").title()
        display = str(value) if value is not None else "Not found"
        print("   " + label.ljust(25) + display)

    print("\nRISK INDICATORS:")
    risk = master.get("risk_indicators", {})
    print("   Reserve Adequacy:  " + str(risk.get('reserve_adequacy')))
    print("   Dev Trend:         " + str(risk.get('development_trend')))
    print("   Risk Factors:      " + ", ".join(risk.get('key_risk_factors', [])))

    print("\nMETHODS USED:")
    for method in master.get("actuarial_methods_used", []):
        print("   - " + method)

    print("\nSUMMARY:")
    print("   " + str(master.get('summary')))

    meta = master.get("meta", {})
    print("\n" + "=" * 50)
    print("Chunks analyzed: " + str(meta.get('chunks_analyzed')))
    print("Model: " + str(meta.get('model_used')))
    print("=" * 50)


def run(pdf_path: str, output_path: str = "outputs/summary.json"):
    print("\nStarting Actuarial Summarizer")
    print("Input:  " + pdf_path)
    print("Output: " + output_path + "\n")

    print("Step 1/4: Extracting text from PDF...")
    raw_text = extract_text_from_pdf(pdf_path)
    cleaned = clean_text(raw_text)
    print("Extracted " + str(len(cleaned)) + " characters\n")

    print("Step 2/4: Selecting relevant chunks...")
    chunks = get_relevant_chunks(cleaned)

    print("\nStep 3/4: Analyzing with LLM...")
    client = get_client()
    all_results = analyze_all_chunks(client, chunks)

    print("\nStep 4/4: Merging results...")
    master = merge_results(all_results, os.path.basename(pdf_path))

    if master:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(master, f, indent=2)
        print("Saved to " + output_path)
        print_executive_summary(master)
    else:
        print("No results generated")
        sys.exit(1)


if __name__ == "__main__":
    pdf = sys.argv[1] if len(sys.argv) > 1 else "pdfs/sample_report.pdf"
    out = sys.argv[2] if len(sys.argv) > 2 else "outputs/summary.json"
    run(pdf, out)
