from pathlib import Path
from shared.errors import SecurityError
PDF_MAGIC = b"%PDF-"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
def validate_upload(data: bytes, maximum: int) -> str:
    if not data or len(data) > maximum: raise SecurityError("Invalid upload size")
    if data.startswith(PDF_MAGIC):
        if b"/JavaScript" in data or b"/Launch" in data or b"/Encrypt" in data: raise SecurityError("Unsafe PDF rejected")
        return "pdf"
    if data.startswith(PNG_MAGIC): return "png"
    if data.startswith(JPEG_MAGIC): return "jpg"
    raise SecurityError("File type is not allowed")
