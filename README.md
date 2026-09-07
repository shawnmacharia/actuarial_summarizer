# ActuaParse AI 📊

> **Zero-Cost, Local Data Engineering Pipeline for Actuarial & Financial Metric Extraction**

`ActuaParse AI` is an end-to-end data engineering pipeline built using a **Medallion Architecture** pattern (Bronze → Silver → Gold). It ingests dense actuarial, insurance, and financial PDFs, extracts key metrics using a local LLM, enforces strict Pydantic data contracts, and persists analytics-ready data to both JSONL and SQLite.

Runs **100% offline**, guarantees zero API costs, and keeps sensitive financial data private.

---

## 🏗️ Architecture Overview

```text
[ Raw PDF ]
     │
     ▼
[ Bronze Layer ]  ──► Raw text ingestion & cleaning (`PyMuPDF`)
     │
     ▼
[ Silver Layer ]  ──► Schema-driven local LLM extraction (`ollama / llama3.2`)
     │                └── Data contract & field validation (`pydantic`)
     │
     ▼
[ Gold Layer ]    ──► Persistence sinks:
                      ├── Data Lake Sink (`.jsonl`)
                      └── Data Warehouse Sink (`SQLite`)




Key Data Engineering Capabilities
Zero-Cost Local LLM Integration: Uses llama3.2 via Ollama for deterministic structured extraction without cloud API expenses.

Strict Data Contracts: Powered by Pydantic 2 to automatically parse edge cases:

Percentage coercion (e.g., "10.7%" → 0.107).

Accounting negative syntax (e.g., "(12.0)" → -12.0).

Denomination scales (e.g., millions, thousands) & ISO currencies (USD, EUR, KES).

Dual Persistence Sinks: Simultaneously appends to append-only JSONL files (Data Lake) and inserts into SQLite (Data Warehouse) for downstream BI tools.

Production Observability: Structured, timestamped CLI logging and explicit error exit codes (0 for success, 1 for failures).

🛠️ Tech Stack
Language: Python 3.10+

Local Inference: Ollama (llama3.2 model)

Ingestion: PyMuPDF

Data Contracts: Pydantic 2

Storage Sinks: SQLite 3 & JSON Lines (.jsonl)

🚀 Quickstart
1. Prerequisites & Ollama Setup
Install Ollama and pull the lightweight 3B model:

Bash
ollama pull llama3.2
2. Environment Installation
Clone the repository and install it as an editable package:

Bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

pip install -e ".[dev]"
3. Usage & CLI Orchestration
Run the production pipeline CLI on any PDF report:

Bash
# Extract single document
pdf-extract data/input/sample.pdf

# Batch process all PDFs in PowerShell
Get-ChildItem -Path "data/input/*.pdf" | ForEach-Object { pdf-extract $_.FullName }
📂 Project Structure
Plaintext
ActuaParse AI/
├── data/
│   ├── input/                # Incoming PDF documents (Bronze source)
│   └── output/               # Gold storage (.jsonl and .db sinks)
├── src/
│   └── pdf_extractor/
│       ├── __init__.py
│       ├── config.py         # Pipeline defaults & Ollama endpoint configurations
│       ├── logger.py         # Standardized logger formatters
│       ├── schema.py         # Silver: Pydantic financial metric data contract
│       ├── prompt_engine.py  # Silver: Schema-injected prompt generator
│       ├── extractor.py      # Bronze: PDF extraction and text preparation
│       ├── summarizer.py     # Pipeline summary and JSON output
│       ├── sink.py           # Gold: Persistence sinks (JSONL & SQLite)
│       └── cli.py            # DataOps: CLI entry point & workflow orchestrator
├── tests/                    # Contract & integration tests
├── pyproject.toml            # Package metadata & entry points
└── README.md
👤 Author
Built as a hands-on AI & Data Engineering Project demonstrating local LLM orchestration, structured data parsing, data quality enforcement, and Medallion architecture patterns.
```
