from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from backend.config import DEFAULT_TOP_K, MAX_TOP_K


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthResponse(BaseModel):
    token: str
    tenant_id: str
    user_id: str


class MeResponse(BaseModel):
    user_id: str
    tenant_id: str
    email: str
    role: str


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    scenario: Literal["study", "job", "create"] | None = None


class WorkspaceResponse(BaseModel):
    id: str
    name: str
    scenario: Literal["study", "job", "create"]


class WorkspaceListItem(WorkspaceResponse):
    doc_count: int


class OkResponse(BaseModel):
    ok: bool = True


class UploadResponse(BaseModel):
    doc_id: str
    job_id: str


class DocumentListItem(BaseModel):
    id: str
    filename: str
    status: str
    page_count: int
    size: int
    created_at: str


class JobStatusResponse(BaseModel):
    status: str
    progress: int
    err: str | None


class ChunkListItem(BaseModel):
    seq: int
    text: str
    page_no: int
    section: str | None


class CitationEvent(BaseModel):
    n: int = Field(ge=1)
    chunk_id: str
    doc: str
    page: int = Field(ge=1)
    section: str | None
    quote: str
    score: float


class EvidenceRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=DEFAULT_TOP_K, ge=1, le=MAX_TOP_K)


class EvidenceResponse(BaseModel):
    message_id: str
    state: Literal["kb", "none"]
    citations: list[CitationEvent]


class ChunkEvidenceResponse(BaseModel):
    chunk_id: str
    document_id: str
    doc: str
    page: int = Field(ge=1)
    section: str | None
    char_start: int
    char_end: int
    text: str
