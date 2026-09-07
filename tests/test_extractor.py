from pathlib import Path

from pdf_extractor.config import settings
from pdf_extractor.extractor import clean_text, extract_text_from_pdf


SAMPLE_PDF = Path(settings.input_dir) / settings.input_filename


def test_sample_pdf_is_readable():
    text = clean_text(extract_text_from_pdf(str(SAMPLE_PDF)))

    assert "Amounts in USD millions" in text
    assert "Operating margin: 10.7%" in text
