from pydantic import BaseModel


class DocumentUploadRequest(BaseModel):
    fileName: str
    documentType: str
    tags: list[str] | None = None
    siteId: int | None = None
    uploadedBy: str | None = None
    department: str | None = None
    siteName: str | None = None
    metadata: dict[str, str] | None = None


class UploadFilePayload(BaseModel):
    fileName: str
    documentType: str
    tags: list[str] | None = None
    siteId: int | None = None
    uploadedBy: str | None = None
    department: str | None = None
    siteName: str | None = None
    metadata: dict[str, str] | None = None


class SearchRequest(BaseModel):
    query: str
    limit: int = 5
    metadata_filters: dict[str, str] | None = None
