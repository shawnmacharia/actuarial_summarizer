# Actuarial Report Summarizer

AI-powered tool that reads dense insurance/actuarial PDFs and extracts
structured risk metrics using a local LLM. No API costs, runs 100% offline.

## What It Does
- Reads any actuarial or insurance PDF
- Scores and selects the most data-rich sections intelligently
- Extracts key metrics via domain-specific actuarial prompting
- Outputs clean structured JSON plus executive summary

## Tech Stack
- Python 3.11+
- Ollama (llama2) — local LLM, completely free, no API key needed
- PyMuPDF — PDF text extraction
- OpenAI Python SDK — Ollama compatible interface

## Setup

1. Install Ollama from https://ollama.com
2. Pull the model: ollama pull llama2
3. Install dependencies: pip install pymupdf openai python-dotenv
4. Run: python summarizer.py pdfs/your_report.pdf

## Project Structure

actuarial_summarizer/
    extractor.py       - PDF reading, cleaning, smart chunking
    prompt_engine.py   - LLM calls, JSON parsing, result merging
    summarizer.py      - Main entry point
    pdfs/              - Input PDFs go here
    outputs/           - JSON results saved here

## Author
Built as part of an AI Engineering learning journey.
Demonstrates: PDF parsing, prompt engineering, structured JSON extraction,
local LLM usage with Ollama.
