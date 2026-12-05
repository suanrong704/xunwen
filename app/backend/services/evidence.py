from __future__ import annotations

from backend.config import PROMPT_TOP_N
from backend.models import EvidenceResponse
from backend.services.citations import citation_event
from backend.services.ids import new_id
from backend.services.retriever import evidence_state, search
from backend.services.tokenizer import normalize_tokens

KB_FALLBACK_TEXT = "未配置生成通道，以下为检索到的原文片段"
NONE_TEXT = "未在知识库中找到相关内容。"


def create_evidence_result(
    conn,
    workspace_id: str,
    user_id: str,
    question: str,
    top_k: int,
    now: str,
) -> EvidenceResponse:
    query_tokens = normalize_tokens(question)
    candidates = search(conn, workspace_id, question, top_k)
    state = evidence_state(candidates, question)
    selected = candidates if state == "kb" else []
    selected = selected[: min(PROMPT_TOP_N, top_k)]
    citations = [
        citation_event(candidate, index, query_tokens)
        for index, candidate in enumerate(selected, start=1)
    ]

    user_message_id = new_id()
    assistant_message_id = new_id()
    assistant_text = KB_FALLBACK_TEXT if state == "kb" else NONE_TEXT
    with conn:
        conn.execute(
            """
            INSERT INTO messages(
                id, workspace_id, user_id, role, content, state, created_at
            ) VALUES(?, ?, ?, 'user', ?, NULL, ?)
            """,
            (user_message_id, workspace_id, user_id, question, now),
        )
        conn.execute(
            """
            INSERT INTO messages(
                id, workspace_id, user_id, role, content, state, created_at
            ) VALUES(?, ?, ?, 'assistant', ?, ?, ?)
            """,
            (
                assistant_message_id,
                workspace_id,
                user_id,
                assistant_text,
                state,
                now,
            ),
        )
        for citation in citations:
            conn.execute(
                """
                INSERT INTO citations(
                    id, message_id, chunk_id, score, page_no, section, quote
                ) VALUES(?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    new_id(),
                    assistant_message_id,
                    citation.chunk_id,
                    citation.score,
                    citation.page,
                    citation.section,
                    citation.quote,
                ),
            )
    return EvidenceResponse(
        message_id=assistant_message_id,
        state=state,
        citations=citations,
    )
