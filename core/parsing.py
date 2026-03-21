from pathlib import Path

def parse_plaintext_resume(file_path: str) -> dict:
    """
        Basic parsing for .txt resumes.
        Later we'll add PDF/DOCX support.
    """

    path = Path(file_path)
    text = path.read_text(encoding="utf-8", errors="ignore")

    # For now, just return raw text; later we'll extract sections

    return {
        "file_name": path.name,
        "raw_text": text,
    }