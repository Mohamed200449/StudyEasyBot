
"""
core/pdf_reader.py
-------------------
Robust PDF text extraction using pdfplumber and PyPDF2 fallbacks.
"""
import io
import pdfplumber
from PyPDF2 import PdfReader

def read_pdf_content(file_bytes: bytes) -> str:
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        if text.strip():
            return text
    except Exception:
        pass

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    except Exception:
        pass

    return text
