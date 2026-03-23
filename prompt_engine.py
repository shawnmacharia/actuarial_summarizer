import json
from openai import OpenAI

ACTUARIAL_SYSTEM_PROMPT = """
You are a senior Fellow of the Casualty Actuarial Society (FCAS).
Extract key actuarial metrics into structured JSON.

RULES:
- Only extract what is explicitly stated, never guess
- If a value is not found, use null
- Respond with valid JSON ONLY. No explanation. No markdown.

EXACT OUTPUT SCHEMA:
{
  "document_type": "string",
  "reporting_period": "string",
  "key_metrics": {
    "loss_ratio": number or null,
    "combined_ratio": number or null,
    "expense_ratio": number or null,
    "reserve_estimate": number or null,
    "premium_written": number or null,
    "claims_incurred": number or null
  },
  "risk_indicators": {
    "reserve_adequacy": "adequate/deficient/redundant/unknown",
    "development_trend": "favorable/unfavorable/stable/unknown",
    "key_risk_factors": ["string"]
  },
  "actuarial_methods_used": ["string"],
  "confidence_level": "high/medium/low",
  "summary": "2-3 sentence plain English summary"
}
"""


def get_client(base_url: str = "http://localhost:11434/v1") -> OpenAI:
    """Initialize Ollama client."""
    return OpenAI(base_url=base_url, api_key="ollama")


def analyze_chunk(client: OpenAI, chunk: str, chunk_number: int) -> str:
    """Send a single chunk to the LLM and return raw response."""
    print(f"   Analyzing chunk {chunk_number}...")

    try:
        response = client.chat.completions.create(
            model="llama3.2",
            temperature=0,
            messages=[
                {"role": "system", "content": ACTUARIAL_SYSTEM_PROMPT},
                {"role": "user", "content": f"Extract actuarial metrics:\n\n{chunk}"}
            ]
        )
        return response.choices[0].message.content

    except Exception as e:
        print(f"   LLM call failed: {e}")
        return ""


def parse_json_safely(raw_output: str) -> dict | None:
    """Extract and parse JSON from model output."""
    if not raw_output:
        return None

    try:
        start = raw_output.find('{')
        end = raw_output.rfind('}') + 1

        if start == -1:
            print("    No JSON found in output")
            return None

        json_only = raw_output[start:end]
        return json.loads(json_only)

    except json.JSONDecodeError as e:
        print(f"   JSON parse failed: {e}")
        return None


def analyze_all_chunks(client: OpenAI, chunks: list) -> list:
    """Loop through all chunks, return list of parsed results."""
    results = []
    failed = []

    for i, chunk in enumerate(chunks):
        raw = analyze_chunk(client, chunk, i + 1)
        parsed = parse_json_safely(raw)

        if parsed:
            results.append(parsed)
            print(f"   Chunk {i+1} success")
        else:
            failed.append(i + 1)
            print(f"    Chunk {i+1} skipped")

    print(f"\n {len(results)}/{len(chunks)} chunks parsed successfully")
    if failed:
        print(f"  Failed chunks: {failed}")

    return results


def merge_results(all_results: list, source_file: str) -> dict | None:
    """Merge all chunk results into one master JSON."""
    if not all_results:
        print(" No results to merge")
        return None

    master = all_results[0].copy()

    # Fill null metrics from other chunks
    for result in all_results[1:]:
        for key, value in result.get("key_metrics", {}).items():
            if master["key_metrics"].get(key) is None and value is not None:
                master["key_metrics"][key] = value

    # Collect unique risk factors
    all_factors = []
    for result in all_results:
        for f in result.get("risk_indicators", {}).get("key_risk_factors", []):
            if f not in all_factors:
                all_factors.append(f)
    master["risk_indicators"]["key_risk_factors"] = all_factors

    # Collect unique methods
    all_methods = []
    for result in all_results:
        for m in result.get("actuarial_methods_used", []):
            if m not in all_methods:
                all_methods.append(m)
    master["actuarial_methods_used"] = all_methods

    master["meta"] = {
        "chunks_analyzed": len(all_results),
        "source_file": source_file,
        "model_used": "llama3.2"
    }

    return master
