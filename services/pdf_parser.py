import pdfplumber
import tempfile
import os

def extract_text_from_pdf(file_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    extracted_text = ""

    try:
        with pdfplumber.open(tmp_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        if row:
                            extracted_text += " | ".join(
                                [str(cell) for cell in row if cell]
                            ) + "\n"
    finally:
        os.unlink(tmp_path)

    return extracted_text.strip()
