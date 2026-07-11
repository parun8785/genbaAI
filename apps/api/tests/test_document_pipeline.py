import io
from pathlib import Path
import sys

from docx import Document as DocxDocument
from openpyxl import Workbook
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api.document_pipeline import chunk_text, extract_text_from_bytes
from apps.api.database import run_migrations


def test_extract_text_from_docx_and_excel_and_pptx():
    docx_bytes = io.BytesIO()
    doc = DocxDocument()
    doc.add_paragraph("雨天時には仮設材の点検を追加する")
    doc.save(docx_bytes)
    assert "仮設材" in extract_text_from_bytes(docx_bytes.getvalue(), "sample.docx")

    workbook = Workbook()
    sheet = workbook.active
    sheet["A1"] = "施工進捗"
    sheet["A2"] = "安全確認"
    excel_buffer = io.BytesIO()
    workbook.save(excel_buffer)
    assert "安全確認" in extract_text_from_bytes(excel_buffer.getvalue(), "sample.xlsx")

    presentation = Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[1])
    slide.shapes.title.text = "近隣対応"
    slide.placeholders[1].text = "事前説明を実施"
    pptx_buffer = io.BytesIO()
    presentation.save(pptx_buffer)
    assert "事前説明" in extract_text_from_bytes(pptx_buffer.getvalue(), "sample.pptx")


def test_chunk_text_splits_with_overlap():
    chunks = chunk_text("雨天時の点検。仮設材の確認。近隣対応の記録。", chunk_size=18, overlap=6)
    assert len(chunks) >= 2
    assert chunks[0] != chunks[1]


def test_extract_text_from_bytes_returns_empty_string_for_invalid_docx_bytes():
    assert extract_text_from_bytes(b"not-a-valid-docx", "sample.docx") == ""


def test_run_migrations_returns_true_when_sql_executed(monkeypatch, tmp_path):
    migration_file = tmp_path / "migrations.sql"
    migration_file.write_text("SELECT 1", encoding="utf-8")

    class FakeCursor:
        def __init__(self):
            self.commands = []

        def execute(self, statement):
            self.commands.append(statement)

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    class FakeConn:
        def __init__(self):
            self.cursor_obj = FakeCursor()

        def cursor(self):
            return self.cursor_obj

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    monkeypatch.setattr("database.psycopg.connect", lambda *args, **kwargs: FakeConn())
    assert run_migrations(str(migration_file)) == [migration_file]
