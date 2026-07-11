import io
from pathlib import Path
import sys

from docx import Document as DocxDocument
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api.main import app

client = TestClient(app)


def test_upload_document_stores_chunks_and_search_result():
    doc = DocxDocument()
    doc.add_paragraph("雨天時には仮設材の点検を追加する。")
    buffer = io.BytesIO()
    doc.save(buffer)

    response = client.post(
        "/api/documents/upload",
        files={"file": ("rain-check.docx", buffer.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        data={
            "documentType": "report",
            "tags": "雨天,仮設材",
            "siteId": "1",
            "uploadedBy": "manager",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["document"]["id"] is not None

    search_response = client.post(
        "/api/search",
        json={"query": "雨天時の仮設材点検", "limit": 3},
    )
    assert search_response.status_code == 200
    assert len(search_response.json()["results"]) >= 1
