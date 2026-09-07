import os

from pydantic import BaseModel


class Settings(BaseModel):
    """Runtime configuration for the local extraction pipeline."""

    ollama_url: str = os.getenv(
        "OLLAMA_URL", "http://localhost:11434/v1"
    )
    model_name: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    temperature: float = 0.0
    output_dir: str = "./data/output"
    input_dir: str = "./data/input"
    input_filename: str = os.getenv("INPUT_FILENAME", "sample.pdf")


settings = Settings()
