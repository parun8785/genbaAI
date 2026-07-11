from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api import database, rag


def test_index_document_persists_metadata(monkeypatch):
    captured = {"statements": []}

    class FakeCursor:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False
        def execute(self, statement, params=None):
            captured["statements"].append((statement, params))

    class FakeConn:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False
        def cursor(self):
            return FakeCursor()

    monkeypatch.setattr(rag, "create_document", lambda **kwargs: {"id": 77, **kwargs})
    monkeypatch.setattr(rag, "get_connection", lambda: FakeConn())
    monkeypatch.setattr(rag, "write_audit_log", lambda **kwargs: None)

    result = rag.RAGStore().index_document(
        file_name="report.docx",
        document_type="report",
        raw_bytes=b"sample text",
        site_id=1,
        uploaded_by="admin",
        tags=["safety"],
        department="工務",
        site_name="東海第3工区",
        metadata={"source": "field"},
    )

    assert result["document"]["id"] == 77
    assert result["document"]["department"] == "工務"
    assert result["document"]["site_name"] == "東海第3工区"
    chunk_statement = next(statement for statement, _ in captured["statements"] if "INSERT INTO document_chunks" in statement)
    assert chunk_statement.startswith("INSERT INTO document_chunks")
    _, chunk_params = next(item for item in captured["statements"] if "INSERT INTO document_chunks" in item[0])
    assert "工務" in chunk_params[3]
    assert "東海第3工区" in chunk_params[3]
    assert "field" in chunk_params[3]


def test_list_documents_returns_metadata(monkeypatch):
    class FakeCursor:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False
        def execute(self, statement, params=None):
            self.statement = statement
        def fetchall(self):
            return [
                {
                    "id": 1,
                    "file_name": "report.pdf",
                    "document_type": "report",
                    "department": "工務",
                    "site_name": "東海第3工区",
                    "tags": ["safety"],
                    "metadata": {"source": "field"},
                }
            ]

    class FakeConn:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False
        def cursor(self):
            return FakeCursor()

    monkeypatch.setattr(database, "get_connection", lambda: FakeConn())

    documents = database.list_documents()

    assert documents[0]["file_name"] == "report.pdf"
    assert documents[0]["department"] == "工務"


def test_search_can_filter_by_department(monkeypatch):
    class FakeCursor:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False
        def execute(self, statement, params=None):
            self.statement = statement
            self.params = params
        def fetchall(self):
            return [("安全点検", {"department": "工務"}, "工務", "東海第3工区", ["safety"])]

    class FakeConn:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False
        def cursor(self):
            return FakeCursor()

    monkeypatch.setattr(rag, "get_connection", lambda: FakeConn())

    results = rag.RAGStore().search("安全", filters={"department": "工務"})

    assert results[0]["snippet"] == "安全点検"
    assert results[0]["metadata"]["department"] == "工務"
