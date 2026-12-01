from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.auth import UserContext, utc_now
from backend.dependencies import get_current_user, get_db
from backend.errors import ApiError
from backend.models import (
    ChunkEvidenceResponse,
    EvidenceRequest,
    EvidenceResponse,
)
from backend.services.evidence import create_evidence_result

router = APIRouter(tags=["evidence"])


def _workspace_exists(conn, workspace_id: str, tenant_id: str) -> bool:
    return (
        conn.execute(
            "SELECT 1 FROM workspaces WHERE id=? AND tenant_id=?",
            (workspace_id, tenant_id),
        ).fetchone()
        is not None
    )


@router.post(
    "/api/workspaces/{workspace_id}/evidence",
    response_model=EvidenceResponse,
)
def evidence(
    workspace_id: str,
    body: EvidenceRequest,
    user: UserContext = Depends(get_current_user),
    conn=Depends(get_db),
) -> EvidenceResponse:
    if not _workspace_exists(conn, workspace_id, user.tenant_id):
        raise ApiError(404, "not_found", "资源不存在。")
    return create_evidence_result(
        conn,
        workspace_id,
        user.user_id,
        body.question,
        body.top_k,
        utc_now(),
    )


@router.get(
    "/api/chunks/{chunk_id}",
    response_model=ChunkEvidenceResponse,
)
def get_chunk(
    chunk_id: str,
    user: UserContext = Depends(get_current_user),
    conn=Depends(get_db),
) -> ChunkEvidenceResponse:
    row = conn.execute(
        """
        SELECT
          c.id AS chunk_id, c.document_id, d.filename AS doc,
          c.page_no AS page, COALESCE(c.section, '') AS section,
          c.char_start, c.char_end, c.text
        FROM chunks c
        JOIN documents d ON d.id=c.document_id
        JOIN workspaces w ON w.id=c.workspace_id
        WHERE c.id=? AND w.tenant_id=? AND d.status='ready'
        """,
        (chunk_id, user.tenant_id),
    ).fetchone()
    if row is None:
        raise ApiError(404, "not_found", "资源不存在。")
    return ChunkEvidenceResponse(**dict(row))
