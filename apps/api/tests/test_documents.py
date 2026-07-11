import io
from pathlib import Path
import sys

from docx import Document as DocxDocument
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api.main import app

client = TestClient(app)


def test_upload_document_and_search():
    doc = DocxDocument()
    doc.add_paragraph("雨天時には仮設材の点検を追加する")
    buffer = io.BytesIO()
    doc.save(buffer)

    upload_response = client.post(
        "/api/documents/upload",
        files={"file": ("施工事例.docx", buffer.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        data={
            "documentType": "report",
            "tags": "土工,雨天",
            "siteId": "1",
            "uploadedBy": "admin",
        },
    )
    assert upload_response.status_code == 200

    search_response = client.post(
        "/api/search",
        json={"query": "雨天時の対応", "limit": 3},
    )
    assert search_response.status_code == 200
    assert len(search_response.json()["results"]) >= 1
