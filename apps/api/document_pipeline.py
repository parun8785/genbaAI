import io
import os
import re
import zipfile
from typing import List

try:
    import pytesseract
except ImportError:  # pragma: no cover - optional dependency
    pytesseract = None

try:
    from PIL import Image
except ImportError:  # pragma: no cover - optional dependency
    Image = None

from docx import Document as DocxDocument
from openpyxl import load_workbook
from pptx import Presentation


PDF_EXTENSIONS = {".pdf"}
WORD_EXTENSIONS = {".docx", ".doc"}
EXCEL_EXTENSIONS = {".xlsx", ".xls", ".csv"}
PPT_EXTENSIONS = {".pptx", ".ppt"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp"}


def extract_text_from_bytes(data: bytes, file_name: str) -> str:
    extension = os.path.splitext(file_name)[1].lower()
    try:
        if extension in WORD_EXTENSIONS:
            return _extract_docx_text(data)
        if extension in EXCEL_EXTENSIONS:
            return _extract_excel_text(data)
        if extension in PPT_EXTENSIONS:
            return _extract_pptx_text(data)
        if extension in PDF_EXTENSIONS:
            return _extract_pdf_text(data)
        if extension in IMAGE_EXTENSIONS:
            return _extract_image_text(data)
    except Exception:
        return ""
    return ""


def _extract_docx_text(data: bytes) -> str:
    try:
        doc = DocxDocument(io.BytesIO(data))
    except Exception:
        return ""
    return "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip())


def _extract_excel_text(data: bytes) -> str:
    try:
        workbook = load_workbook(io.BytesIO(data), data_only=True)
    except Exception:
        return ""
    texts: List[str] = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows(values_only=True):
            texts.append(" ".join(str(cell) for cell in row if cell is not None))
    return "\n".join(text for text in texts if text)


def _extract_pptx_text(data: bytes) -> str:
    try:
        presentation = Presentation(io.BytesIO(data))
    except Exception:
        return ""
    texts: List[str] = []
    for slide in presentation.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                texts.append(shape.text)
    return "\n".join(text for text in texts if text)


def _extract_pdf_text(data: bytes) -> str:
    try:
        import pypdf
    except ImportError:
        return ""
    reader = pypdf.PdfReader(io.BytesIO(data))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if not text:
            text = ""
        pages.append(text)
    return "\n".join(pages)


def _extract_image_text(data: bytes) -> str:
    if pytesseract is None or Image is None:
        return ""
    try:
        tess_cmd = os.getenv("TESSERACT_CMD")
        if tess_cmd:
            pytesseract.pytesseract.tesseract_cmd = tess_cmd
        image = Image.open(io.BytesIO(data)).convert("RGB")
        return pytesseract.image_to_string(image)
    except Exception:
        return ""


def chunk_text(text: str, chunk_size: int = 200, overlap: int = 50) -> list[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    sentences = [segment.strip() for segment in re.split(r"(?<=[。.!?])", normalized) if segment.strip()]
    if not sentences:
        return [normalized[:chunk_size]]

    chunks: List[str] = []
    current: list[str] = []
    current_length = 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        if current and current_length + len(sentence) > chunk_size:
            chunks.append(" ".join(current))
            current = []
            current_length = 0

        if overlap > 0 and chunks and not current:
            tail = chunks[-1].split()[-max(1, overlap // 2):]
            if tail:
                current = tail
                current_length = len(" ".join(current))

        current.append(sentence)
        current_length += len(sentence)

    if current:
        chunks.append(" ".join(current))

    if not chunks:
        return [normalized[:chunk_size]]

    return chunks
