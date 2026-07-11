import os
import re
import re
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .auth import get_current_user, require_permission
from .auth_config import get_entra_config
from .database import create_daily_report, create_site, initialize_database, list_documents, write_audit_log
from .rag import RAGStore
from .schemas import DocumentUploadRequest, SearchRequest
from .weekly_digest import build_weekly_digest

app = FastAPI(title="Field AI API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
rag_store = RAGStore()


@app.on_event("startup")
def startup_event() -> None:
    initialize_database(auto_seed=os.getenv("AUTO_SEED_DATA", "false").lower() == "true")


class DailyReportInput(BaseModel):
    siteName: str
    date: str
    rawText: str


class DailyReportSummary(BaseModel):
    workItems: list[str]
    personnelCount: int | None
    issues: list[str]
    progress: str


class DailyReportResponse(BaseModel):
    siteName: str
    date: str
    summary: DailyReportSummary
    status: str


@app.get("/health")
def health_check():
    config = get_entra_config()
    return {"status": "ok", "entraIdEnabled": config.enabled}


@app.post("/api/daily-reports", response_model=DailyReportResponse)
def create_daily_report_endpoint(payload: DailyReportInput):
    work_items = []
    for keyword in ["土工", "コンクリート打設", "配管", "解体", "設備", "仮設", "舗装"]:
        if keyword in payload.rawText:
            work_items.append(keyword)

    if not work_items:
        work_items = ["一般作業"]

    personnel_count = None
    personnel_match = re.search(r"(\d+)名", payload.rawText)
    if personnel_match:
        personnel_count = int(personnel_match.group(1))

    issues = []
    if "雨" in payload.rawText:
        issues.append("雨天による作業中断")
    if "課題" in payload.rawText:
        issues.append("現場課題あり")

    summary = DailyReportSummary(
        workItems=work_items,
        personnelCount=personnel_count,
        issues=issues,
        progress="順調" if "順調" in payload.rawText else "要確認",
    )

    try:
        site = create_site(payload.siteName)
        create_daily_report(site["id"], payload.date, payload.rawText, "\n".join(summary.issues))
        write_audit_log(actor="system", action="daily_report_created", target_type="site", target_id=str(site["id"]), details={"date": payload.date})
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return DailyReportResponse(
        siteName=payload.siteName,
        date=payload.date,
        summary=summary,
        status="draft",
    )


@app.post("/api/documents/upload")
def upload_document(
    file: UploadFile = File(...),
    documentType: str = Form("report"),
    tags: str | None = Form(None),
    siteId: int | None = Form(None),
    uploadedBy: str | None = Form(None),
    department: str | None = Form(None),
    siteName: str | None = Form(None),
    metadata: str | None = Form(None),
):
    context = get_current_user()
    try:
        require_permission(context, "manager")
        file_bytes = file.file.read()
        tag_list = [tag.strip() for tag in (tags or "").split(",") if tag.strip()]
        parsed_metadata = {}
        if metadata:
            for item in metadata.split(","):
                if "=" in item:
                    key, value = item.split("=", 1)
                    parsed_metadata[key.strip()] = value.strip()
        result = rag_store.index_document(
            file.filename or "upload.bin",
            documentType,
            file_bytes,
            siteId,
            uploadedBy,
            tag_list,
            department=department,
            site_name=siteName,
            metadata=parsed_metadata,
        )
        write_audit_log(actor=context.user_id or "unknown", action="document_uploaded", target_type="document", target_id=str(result["document"]["id"]), details={"fileName": file.filename})
        return {"ok": True, "document": result["document"], "chunks": result["chunks"]}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/documents")
def list_document_documents():
    context = get_current_user()
    require_permission(context, "field")
    return list_documents()


@app.get("/api/weekly-digest")
def weekly_digest():
    return build_weekly_digest()


@app.post("/api/search")
def search_documents(payload: SearchRequest):
    context = get_current_user()
    require_permission(context, "field")
    write_audit_log(actor=context.user_id or "user", action="document_searched", target_type="search", target_id=None, details={"query": payload.query})
    filters = {}
    if payload.metadata_filters:
        filters.update(payload.metadata_filters)
    results = rag_store.search(payload.query, limit=payload.limit, filters=filters)
    return {
        "query": payload.query,
        "results": results,
    }
