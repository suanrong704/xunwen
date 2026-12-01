from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, File, Query, Request, UploadFile

from backend.auth import UserContext, utc_now
from backend.config import MAX_UPLOAD_BYTES
from backend.dependencies import AppContext, get_context, get_current_user, get_db
from backend.errors import ApiError
from backend.models import ChunkListItem, DocumentListItem, OkResponse, UploadResponse
from backend.services.ids import new_id

router = APIRouter(tags=["documents"])

ALLOWED_EXTENSIONS = {"pdf", "docx", "xlsx", "csv", "pptx", "txt", "md"}
MAX_CHUNKS_PAGE = 50


def _workspace_exists(conn, workspace_id: str, tenant_id: str) -> bool:
    return (
        conn.execute(
            "SELECT 1 FROM workspaces WHERE id=? AND tenant_id=?",
            (workspace_id, tenant_id),
        ).fetchone()
        is not None
    )


@router.post(
    "/api/workspaces/{workspace_id}/documents",
    response_model=UploadResponse,
    status_code=202,
)
async def upload_document(
    workspace_id: str,
    request: Request,
    file: UploadFile = File(...),
    user: UserContext = Depends(get_current_user),
    context: AppContext = Depends(get_context),
    conn=Depends(get_db),
) -> UploadResponse:
    if not _workspace_exists(conn, workspace_id, user.tenant_id):
        raise ApiError(404, "not_found", "资源不存在。")
    display_name = Path(file.filename or "upload").name
    extension = Path(display_name).suffix.lower().lstrip(".")
    if extension not in ALLOWED_EXTENSIONS:
        raise ApiError(422, "invalid_file_type", "文件类型不受支持。")

    doc_id = new_id()
    job_id = new_id()
    relative_path = f"{workspace_id}/{doc_id}.{extension}"
    destination = context.settings.data_dir / "files" / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    size = 0
    try:
        with destination.open("wb") as stream:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise ApiError(422, "file_too_large", "文件超过上传大小限制。")
                stream.write(chunk)
        created_at = utc_now()
        with conn:
            conn.execute(
                """
                INSERT INTO documents(
                    id, workspace_id, filename, mime, size, path, status,
                    page_count, err, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'pending', 0, NULL, ?)
                """,
                (
                    doc_id,
                    workspace_id,
                    display_name,
                    file.content_type or "application/octet-stream",
                    size,
                    relative_path,
                    created_at,
                ),
            )
            conn.execute(
                """
                INSERT INTO jobs(
                    id, workspace_id, document_id, status, progress,
                    err, created_at
                ) VALUES (?, ?, ?, 'pending', 0, NULL, ?)
                """,
                (job_id, workspace_id, doc_id, created_at),
            )
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        await file.close()

    request.app.state.parse_queue.enqueue(job_id)
    return UploadResponse(doc_id=doc_id, job_id=job_id)


@router.get(
    "/api/workspaces/{workspace_id}/documents",
    response_model=list[DocumentListItem],
)
def list_documents(
    workspace_id: str,
    user: UserContext = Depends(get_current_user),
    conn=Depends(get_db),
) -> list[DocumentListItem]:
    if not _workspace_exists(conn, workspace_id, user.tenant_id):
        raise ApiError(404, "not_found", "资源不存在。")
    rows = conn.execute(
        """
        SELECT id, filename, status, page_count, size, created_at
        FROM documents
        WHERE workspace_id=?
        ORDER BY created_at, id
        """,
        (workspace_id,),
    ).fetchall()
    return [DocumentListItem(**dict(row)) for row in rows]


@router.get(
    "/api/documents/{document_id}/chunks",
    response_model=list[ChunkListItem],
)
def list_chunks(
    document_id: str,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=MAX_CHUNKS_PAGE),
    user: UserContext = Depends(get_current_user),
    conn=Depends(get_db),
) -> list[ChunkListItem]:
    allowed = conn.execute(
        """
        SELECT 1
        FROM documents d
        JOIN workspaces w ON w.id=d.workspace_id
        WHERE d.id=? AND w.tenant_id=?
        """,
        (document_id, user.tenant_id),
    ).fetchone()
    if allowed is None:
        raise ApiError(404, "not_found", "资源不存在。")
    rows = conn.execute(
        """
        SELECT seq, text, page_no, section
        FROM chunks
        WHERE document_id=?
        ORDER BY seq
        LIMIT ? OFFSET ?
        """,
        (document_id, limit, offset),
    ).fetchall()
    return [ChunkListItem(**dict(row)) for row in rows]
