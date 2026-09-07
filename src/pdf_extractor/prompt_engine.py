import json

from openai import OpenAI

from .config import settings
from .logger import get_logger
from .schema import FinancialMetrics


SYSTEM_INSTRUCTION = """You are an expert financial data extraction system.
Extract structured financial information from the document text provided.

CRITICAL PIPELINE RULES:
1. Output ONLY a valid JSON object matching the target schema below. No markdown,
   preamble, or explanation text.
2. Target JSON Schema:
{schema}

3. Field Rules:
   - Extract an ISO currency code when present; default to USD if ambiguous.
   - Identify whether figures are in units, thousands, millions, or billions.
   - Return margins as percentages or decimals; they will be normalized downstream.
   - Use explicit null values for fields that are not present.
   - Extract only facts stated in the document. Never infer missing values.
"""

log = get_logger("pdf_extractor.prompt_engine")


def build_prompt(raw_text: str, max_chars: int = 10000) -> str:
    """Build a schema-driven extraction prompt from Bronze-layer text."""
    schema_definition = json.dumps(FinancialMetrics.model_json_schema(), indent=2)
    formatted_instruction = SYSTEM_INSTRUCTION.format(schema=schema_definition)
    return (
        f"{formatted_instruction}\n\n"
        f"[DOCUMENT CONTENT START]\n{raw_text[:max_chars]}\n[DOCUMENT CONTENT END]"
    )


def get_client() -> OpenAI:
    """Initialize the Ollama-compatible OpenAI client."""
    return OpenAI(base_url=settings.ollama_url, api_key="ollama")


def analyze_chunk(client: OpenAI, chunk: str, chunk_number: int) -> str:
    """Send a single chunk to the local model and return its raw response."""
    log.info("Analyzing chunk %d", chunk_number)
    try:
        response = client.chat.completions.create(
            model=settings.model_name,
            temperature=settings.temperature,
            messages=[{"role": "user", "content": build_prompt(chunk)}],
        )
        return response.choices[0].message.content or ""
    except Exception as exc:
        log.error("LLM call failed: %s", exc)
        return ""


def parse_json_safely(raw_output: str) -> dict | None:
    """Extract and validate a JSON contract from model output."""
    if not raw_output:
        return None
    try:
        start = raw_output.find("{")
        end = raw_output.rfind("}") + 1
        if start == -1:
            log.error("No JSON found in model output")
            return None
        return FinancialMetrics.model_validate_json(raw_output[start:end]).model_dump()
    except (json.JSONDecodeError, ValueError) as exc:
        log.error("Contract parse failed: %s", exc)
        return None


def analyze_all_chunks(client: OpenAI, chunks: list[str]) -> list[dict]:
    """Analyze each chunk and return validated results."""
    results = []
    failed = []
    for index, chunk in enumerate(chunks):
        parsed = parse_json_safely(analyze_chunk(client, chunk, index + 1))
        if parsed:
            results.append(parsed)
            log.info("Chunk %d validated successfully", index + 1)
        else:
            failed.append(index + 1)
            log.warning("Chunk %d skipped", index + 1)
    log.info("%d/%d chunks parsed successfully", len(results), len(chunks))
    if failed:
        log.warning("Failed chunks: %s", failed)
    return results


def merge_results(all_results: list[dict], source_file: str) -> dict | None:
    """Merge validated chunk results into one contract plus pipeline metadata."""
    if not all_results:
        log.warning("No results to merge")
        return None
    master = all_results[0].copy()
    for result in all_results[1:]:
        for key, value in result.items():
            if master.get(key) is None and value is not None:
                master[key] = value
    master = FinancialMetrics.model_validate(master).model_dump()
    master["meta"] = {
        "chunks_analyzed": len(all_results),
        "source_file": source_file,
        "model_used": settings.model_name,
    }
    return master
