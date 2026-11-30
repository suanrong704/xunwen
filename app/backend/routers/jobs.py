from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.auth import UserContext
from backend.dependencies import get_current_user, get_db
from backend.errors import ApiError
from backend.models import JobStatusResponse

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/{job_id}", response_model=JobStatusResponse)
def get_job(
    job_id: str,
    user: UserContext = Depends(get_current_user),
    conn=Depends(get_db),
) -> JobStatusResponse:
    row = conn.execute(
        """
        SELECT j.status, j.progress, j.err
        FROM jobs j
        JOIN workspaces w ON w.id=j.workspace_id
        WHERE j.id=? AND w.tenant_id=?
        """,
        (job_id, user.tenant_id),
    ).fetchone()
    if row is None:
        raise ApiError(404, "not_found", "资源不存在。")
    return JobStatusResponse(**dict(row))
