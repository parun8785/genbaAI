import os
from typing import Any

import json

from .ai_adapter import AIAdapter
from .document_pipeline import chunk_text, extract_text_from_bytes
from .database import create_document, get_connection, write_audit_log


class RAGStore:
    def __init__(self):
        self.provider = os.getenv("RAG_PROVIDER", "keyword")
        self.ai = AIAdapter(os.getenv("AI_PROVIDER"))

    def index_document(
        self,
        file_name: str,
        document_type: str,
        raw_bytes: bytes,
        site_id: int | None,
        uploaded_by: str | None,
        tags: list[str] | None,
        department: str | None = None,
        site_name: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        text = extract_text_from_bytes(raw_bytes, file_name)
        if not text.strip():
            text = f"Document uploaded: {file_name}"
        chunks = chunk_text(text, chunk_size=180, overlap=40)
        embeddings = [self.ai.embed(chunk) for chunk in chunks]
        document = create_document(
            file_name=file_name,
            document_type=document_type,
            source_uri=None,
            uploaded_by=uploaded_by,
            site_id=site_id,
            tags=tags,
            department=department,
            site_name=site_name,
            metadata=metadata,
        )
        conn = get_connection()
        if conn is None:
            return {"document": document, "chunks": chunks, "embeddings": embeddings}
        try:
            with conn:
                with conn.cursor() as cur:
                    for index, chunk in enumerate(chunks):
                        cur.execute(
                            "INSERT INTO document_chunks (document_id, chunk_index, content, metadata) VALUES (%s, %s, %s, %s)",
                            (document["id"], index, chunk, json.dumps({"department": department, "site_name": site_name, **(metadata or {})}, ensure_ascii=False)),
                        )
                    for tag in tags or []:
                        cur.execute(
                            "INSERT INTO knowledge_tags (document_id, tag_name, tag_type, confidence) VALUES (%s, %s, %s, %s)",
                            (document["id"], tag, "auto", 0.9),
                        )
        except Exception:
            return {"document": document, "chunks": chunks, "embeddings": embeddings}
        write_audit_log(actor=uploaded_by or "unknown", action="document_indexed", target_type="document", target_id=str(document["id"]), details={"fileName": file_name, "department": department, "siteName": site_name})
        return {"document": document, "chunks": chunks, "embeddings": embeddings}

    def search(self, query: str, limit: int = 5, filters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        conn = get_connection()
        if conn is None:
            return [{"title": "見本文書", "snippet": "雨天時の仮設材点検が重要です。"}]
        with conn:
            with conn.cursor() as cur:
                base_query = "SELECT content, metadata FROM document_chunks WHERE content ILIKE %s"
                params: list[Any] = [f"%{query}%"]
                if filters:
                    if filters.get("department"):
                        base_query += " AND metadata->>'department' = %s"
                        params.append(filters["department"])
                    if filters.get("site_name"):
                        base_query += " AND metadata->>'site_name' = %s"
                        params.append(filters["site_name"])
                base_query += " LIMIT %s"
                params.append(limit)
                cur.execute(base_query, tuple(params))
                rows = cur.fetchall()
        return [{"title": "インデックス文書", "snippet": row[0], "metadata": row[1]} for row in rows]
