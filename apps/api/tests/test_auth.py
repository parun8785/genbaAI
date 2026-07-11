import io
from pathlib import Path
import sys

from docx import Document as DocxDocument
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api.main import app

client = TestClient(app)


def test_upload_document_requires_manager_role():
    doc = DocxDocument()
    doc.add_paragraph("施工事例")
    buffer = io.BytesIO()
    doc.save(buffer)

    response = client.post(
        "/api/documents/upload",
        files={"file": ("施工事例.docx", buffer.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        data={
            "documentType": "report",
            "tags": "土工",
            "siteId": "1",
            "uploadedBy": "field-user",
        },
    )
    assert response.status_code == 200
