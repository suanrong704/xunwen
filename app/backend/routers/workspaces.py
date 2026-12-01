from __future__ import annotations

import logging
import shutil
import time

from fastapi import APIRouter, Depends

from backend.auth import UserContext, utc_now
from backend.config import FILE_DELETE_RETRIES
from backend.dependencies import AppContext, get_context, get_current_user, get_db
from backend.errors import ApiError
from backend.models import OkResponse, WorkspaceCreate, WorkspaceListItem, WorkspaceResponse
from backend.services.ids import new_id
from backend.services.scenario import infer_scenario

router = APIRouter(prefix="/api/workspaces", tags=["workspaces"])
logger = logging.getLogger(__name__)


@router.get("", response_model=list[WorkspaceListItem])
def list_workspaces(
    user: UserContext = Depends(get_current_user),
    conn=Depends(get_db),
) -> list[WorkspaceListItem]:
    rows = conn.execute(
        """
        SELECT w.id, w.name, w.scenario, COUNT(d.id) AS doc_count
        FROM workspaces w
        LEFT JOIN documents d ON d.workspace_id = w.id
        WHERE w.tenant_id = ?
        GROUP BY w.id, w.name, w.scenario
        ORDER BY w.created_at, w.id
        """,
        (user.tenant_id,),
    ).fetchall()
    return [WorkspaceListItem(**dict(row)) for row in rows]


@router.post("", response_model=WorkspaceResponse, status_code=201)
def create_workspace(
    body: WorkspaceCreate,
    user: UserContext = Depends(get_current_user),
    conn=Depends(get_db),
) -> WorkspaceResponse:
    scenario = body.scenario or infer_scenario(body.name)
    workspace_id = new_id()
    with conn:
        conn.execute(
            """
            INSERT INTO workspaces(
                id, tenant_id, name, scenario, created_at
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                workspace_id,
                user.tenant_id,
                body.name,
                scenario,
                utc_now(),
            ),
        )
    return WorkspaceResponse(id=workspace_id, name=body.name, scenario=scenario)


@router.delete("/{workspace_id}", response_model=OkResponse)
def delete_workspace(
    workspace_id: str,
    user: UserContext = Depends(get_current_user),
    context: AppContext = Depends(get_context),
    conn=Depends(get_db),
) -> OkResponse:
    row = conn.execute(
        "SELECT id FROM workspaces WHERE id = ? AND tenant_id = ?",
        (workspace_id, user.tenant_id),
    ).fetchone()
    if row is None:
        raise ApiError(404, "not_found", "资源不存在。")
    workspace_dir = context.settings.data_dir / "files" / workspace_id
    with conn:
        conn.execute(
            """
            DELETE FROM citations
            WHERE message_id IN (
                SELECT id FROM messages WHERE workspace_id=?
            )
            """,
            (workspace_id,),
        )
        conn.execute(
            """
            DELETE FROM web_sources
            WHERE message_id IN (
                SELECT id FROM messages WHERE workspace_id=?
            )
            """,
            (workspace_id,),
        )
        conn.execute("DELETE FROM messages WHERE workspace_id=?", (workspace_id,))
        conn.execute("DELETE FROM summaries WHERE workspace_id=?", (workspace_id,))
        conn.execute("DELETE FROM shares WHERE workspace_id=?", (workspace_id,))
        conn.execute("DELETE FROM api_tokens WHERE workspace_id=?", (workspace_id,))
        conn.execute(
            "DELETE FROM usage_events WHERE workspace_id=?",
            (workspace_id,),
        )
        conn.execute(
            """
            DELETE FROM chunks_fts
            WHERE rowid IN (
                SELECT rowid FROM chunks WHERE workspace_id = ?
            )
            """,
            (workspace_id,),
        )
        conn.execute("DELETE FROM chunks WHERE workspace_id = ?", (workspace_id,))
        conn.execute("DELETE FROM jobs WHERE workspace_id = ?", (workspace_id,))
        conn.execute(
            "DELETE FROM documents WHERE workspace_id = ?",
            (workspace_id,),
        )
        conn.execute("DELETE FROM token_df WHERE workspace_id = ?", (workspace_id,))
        conn.execute(
            "DELETE FROM workspaces WHERE id = ? AND tenant_id = ?",
            (workspace_id, user.tenant_id),
        )

    if workspace_dir.exists():
        last_error = None
        for attempt in range(FILE_DELETE_RETRIES):
            try:
                shutil.rmtree(workspace_dir)
                last_error = None
                break
            except OSError as exc:
                last_error = exc
                if attempt + 1 < FILE_DELETE_RETRIES:
                    time.sleep(0.05 * (attempt + 1))
        if last_error is not None:
            logger.error(
                "workspace file cleanup failed for %s: %s",
                workspace_id,
                last_error,
            )
            raise ApiError(
                500,
                "internal_error",
                "工作区已删除，但文件清理失败。",
            )
    return OkResponse()
