# 循文 M2 Evidence Loop Implementation Plan

> 2026-12-05 修正（CHG-12）：原计划以内部候选 29/30 判定首位引用通过，口径错误。
> 实际交付为 28/30 = 93.3%，AC-22 未通过。功能任务已完成，产品负责人批准带已知偏差
> 进入 M3，但不豁免 G3/发布门禁。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development
> (recommended) or superpowers:executing-plans to implement this plan task-by-task.
> Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** 完成无模型证据闭环：统一 citation 事件契约、持久化消息与引用、提供原文详情 API、
实现可点击的三栏证据界面，并以真实 citation 契约重跑 45 题，达到 M2/G3 门限。

**Architecture:** M2 新增非流式 `POST /api/workspaces/{wid}/evidence` 作为 M3 SSE 之前的同源证据入口。
该入口复用 `search()` 与三态判定，在同一事务中写入 user/assistant 消息和 citations，并返回最多
`min(PROMPT_TOP_N, top_k)` 个 `CitationEvent`。M3 的 `citation` SSE 事件直接复用同一个 DTO；M2
不实现模型、SSE、分享、摘要或外部接口。

**Tech Stack:** Python 3.13.6, FastAPI 0.165.0, SQLite 3.50.4/FTS5, Pico CSS,
原生 HTML/JavaScript, stdlib unittest.

**Spec:** `docs/spec/OPC实现基准文档.md`

**Process:** `docs/spec/OPC开发流程.md`

## Global Constraints

- M2 范围：FR-03 全格式、FR-06 引用溯源、AC-04、AC-05、AC-19、AC-22。
- M2 不实现 SSE、模型生成、右侧摘要/分享入口、网页搜索、API Token 或 OpenAI 兼容端点。
- `RAG_COVERAGE_IDF_MIN=0.40`、`RAG_MIN_HITS=2`、`SECTION_TITLE_IDF_WEIGHT=1.0` 保持不变。
- 当前全量基线：answer hit `0.933`，negative none `1.000`，state accuracy `0.956`，
  first citation target `0.933`，`negative_max=0.391`。
- `negative_max` 距阈值仅 `0.009`；任何 citation、chunk、section、token、IDF 或检索 SQL 改动后，
  当轮必须立即运行无参 45 题评测。
- citation 门禁读取 `chunks.text` 全文；`quote` 只用于展示，不参与关键词判定。
- citation 的 `doc`、`page`、`chunk_id` 必须来自当前工作区、当前用户可访问的 ready 文档。
- 所有中文用户文案来自 `web/i18n/zh.json`；`en.json` 保持合法空壳。
- 所有用户可控文本通过 `textContent` 写入，不使用 `innerHTML`。
- 所有新增数据库写操作使用事务；时间使用 UTC ISO 8601；文本使用 UTF-8。
- DOCX 短节策略必须先写 `CHG`，不得在实现提交中静默改变 chunk 边界。
- 每个任务完成时运行聚焦测试；任何检索行为改动后立即运行 45 题观测。

## Checkpoints

- **C1:** Task 1–2，contract、CitationEvent 与 quote 纯函数落地。
- **C2:** Task 3–4，evidence API、消息/引用持久化、chunk 详情和右侧面板。
- **C3:** Task 5，citation 口径接入评测并立即重跑 45 题；只门禁
  `hit>=90%`、`none=100%`、`negative_max<0.40`，首位页如实观测。
- **C3.5:** Task 6，`study-06` 首位引用诊断并记录接受或 CHG 结论。
- **C4:** Task 7，DOCX 短节 CHG 实验与即时 45 题复核；首位页 `>=0.95` 在此判定。
- **C5:** Task 8–10，AC-19 清理、七格式 E2E、全部测试和 M2 gate 报告。

每个 checkpoint 停下汇报。只有 C5 通过后，README 才能标记 “M2 complete”。

---

## File Structure

### Backend

- Create: `app/backend/services/citations.py` — `CitationEvent`、确定性 quote 和 candidate 映射。
- Create: `app/backend/services/evidence.py` — 无模型 evidence 编排、消息/引用事务。
- Create: `app/backend/routers/evidence.py` — evidence 与 chunk 详情 HTTP 接口。
- Modify: `app/backend/models.py` — evidence 请求/响应和 chunk 详情模型。
- Modify: `app/backend/main.py` — 注册 evidence router。
- Modify: `app/backend/routers/workspaces.py` — AC-19 全表删除。
- Modify: `app/backend/services/chunker.py` — 仅在 CHG 获批后支持 DOCX 相邻短节合并。
- Modify: `app/backend/services/parse_queue.py` — 对 DOCX 传入短节合并开关。
- Modify: `tools/run_eval.py` — 使用同一 `CitationEvent`，门禁读取全文。

### Frontend

- Modify: `app/web/index.html` — 三栏证据界面。
- Modify: `app/web/app.js` — 登录/工作区/上传/evidence/citation 交互。
- Modify: `app/web/style.css` — 三栏、状态色、引用芯片与原文高亮。
- Create: `web/i18n/zh.json` — 全部中文用户文案。
- Create: `web/i18n/en.json` — 合法空壳。
- Modify: `app/backend/static_routes.py` — `/i18n` 静态挂载。

### Contracts And Evidence

- Create: `docs/changes/CHG-20261201-09.md` — evidence bridge 与 citation contract。
- Create: `docs/adr/0022-evidence-bridge-and-citation-contract.md`。
- Create: `docs/changes/CHG-20261201-10.md` — DOCX 相邻短节合并。
- Create: `docs/adr/0023-docx-short-section-merge.md`。
- Modify: `docs/spec/OPC实现基准文档.md`。
- Modify: `docs/adr/README.md`。
- Create: `docs/reports/m2-gate.md`。

### Tests

- Create: `tests/test_citations.py`
- Create: `tests/test_evidence_api.py`
- Create: `tests/test_frontend_assets.py`
- Create: `tests/test_docx_chunk_merge.py`
- Modify: `tests/test_eval_tool.py`
- Modify: `tests/test_workspaces.py`
- Modify: `tests/test_m1_e2e.py`

---

## Task 1: Close M2 contracts

**Files:**
- Modify: `docs/spec/OPC实现基准文档.md`
- Create: `docs/changes/CHG-20261201-09.md`
- Create: `docs/adr/0022-evidence-bridge-and-citation-contract.md`
- Modify: `docs/adr/README.md`

**Interfaces:**
- Produces: M2 non-streaming evidence API, canonical `CitationEvent`, quote rules and chunk detail API.

- [x] **Step 1: Add the M2 evidence bridge contract**

Add to section 6.5:

```text
POST /api/workspaces/{wid}/evidence
body: {"question":"...","top_k":8}
200:
{
  "message_id": "...",
  "state": "kb|none",
  "citations": [
    {
      "n": 1,
      "chunk_id": "...",
      "doc": "制度.pdf",
      "page": 3,
      "section": "第二章 考勤",
      "quote": "...",
      "score": 0.62
    }
  ]
}
```

This is the M2 non-streaming bridge. M3 must reuse the same citation object in SSE events.

- [x] **Step 2: Add chunk detail contract**

Add:

```text
GET /api/chunks/{chunk_id}
200:
{
  "chunk_id":"...",
  "document_id":"...",
  "doc":"制度.pdf",
  "page":3,
  "section":"第二章 考勤",
  "char_start":120,
  "char_end":480,
  "text":"完整 chunk 原文"
}
```

The endpoint is tenant-scoped and returns only chunks from ready documents.

- [x] **Step 3: Fix quote semantics**

Add:

```text
quote 是 chunk.text 的确定性展示窗口，最多 CITATION_QUOTE_MAX_CHARS 个字符。
优先从查询 token 在 chunk.text 中最早出现的位置向前保留上下文；
找不到原文位置时从 chunk.text 开头截取。
quote 不参与 AC-22 关键词门禁；门禁只读取 chunks.text 全文。
```

- [x] **Step 4: Record CHG and ADR**

`CHG-20261201-09` records the new bridge endpoint and quote semantics.
ADR-0022 records that M2 and M3 share one citation DTO and that full text is fetched by
`chunk_id`, not embedded in the citation event. It also fixes the lifecycle: `/evidence`
remains a supported non-streaming endpoint after M3; `/chat` must reuse the same
`EvidenceService` and citation DTO rather than duplicate retrieval or persistence.

- [x] **Step 5: Verify docs and commit**

```powershell
git diff --check
git add docs/spec/OPC实现基准文档.md docs/changes/CHG-20261201-09.md docs/adr/0022-evidence-bridge-and-citation-contract.md docs/adr/README.md
git commit -m "docs(M2): define evidence bridge and citation contract"
```

---

## Task 2: CitationEvent and deterministic quote

**Files:**
- Create: `app/backend/services/citations.py`
- Modify: `app/backend/models.py`
- Test: `tests/test_citations.py`

**Interfaces:**
- Consumes: `SearchCandidate`, query tokens and 1-based citation ordinal.
- Produces:
  - `CitationEvent` Pydantic model with fields `n`, `chunk_id`, `doc`, `page`,
    `section`, `quote`, `score`.
  - `quote_window(text: str, query_tokens: list[str], max_chars: int) -> str`.
  - `citation_event(candidate: SearchCandidate, n: int, query_tokens: list[str]) -> CitationEvent`.

- [x] **Step 1: Write failing citation tests**

```python
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import CITATION_QUOTE_MAX_CHARS
from backend.services.citations import quote_window
from backend.services.retriever import SearchCandidate


class CitationTest(unittest.TestCase):
    def test_quote_is_bounded_and_contains_query_token(self):
        text = "前置说明" * 20 + "第 7 天规则" + "后续说明" * 30
        quote = quote_window(text, ["第", "7", "天"], CITATION_QUOTE_MAX_CHARS)
        self.assertLessEqual(len(quote), CITATION_QUOTE_MAX_CHARS)
        self.assertIn("第 7 天规则", quote)

    def test_fallback_quote_starts_at_chunk_start(self):
        text = "甲" * 300
        quote = quote_window(text, ["不存在"], CITATION_QUOTE_MAX_CHARS)
        self.assertEqual(quote, text[:CITATION_QUOTE_MAX_CHARS])

    def test_citation_event_uses_full_chunk_metadata(self):
        candidate = SearchCandidate(
            chunk_id="c1",
            document_id="d1",
            document_name="制度.pdf",
            seq=1,
            text="第二章 考勤。第 7 天规则。",
            page_no=7,
            section="第二章 考勤",
            char_start=100,
            char_end=130,
            bm25_score=-1.0,
            score_norm=1.0,
            coverage_idf=0.8,
            hits=2,
        )
        event = citation_event(candidate, 1, ["第", "7", "天"])
        self.assertEqual(event.n, 1)
        self.assertEqual(event.chunk_id, "c1")
        self.assertEqual(event.doc, "制度.pdf")
        self.assertEqual(event.page, 7)
        self.assertEqual(event.section, "第二章 考勤")
        self.assertLessEqual(len(event.quote), CITATION_QUOTE_MAX_CHARS)
```

- [x] **Step 2: Run the failing test**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_citations.py -v
```

Expected: FAIL because `backend.services.citations` does not exist.

- [x] **Step 3: Implement the minimal pure functions**

Add `CitationEvent` to `models.py`.
In `citations.py`, search for the earliest case-insensitive raw token occurrence.
Choose a window no longer than `max_chars`, centered around the match. Clamp to the
string bounds. If no token is found, return `text[:max_chars]`.

- [x] **Step 4: Run citation tests**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_citations.py -v
```

Expected: PASS.

- [x] **Step 5: Commit**

```powershell
git add app/backend/models.py app/backend/services/citations.py tests/test_citations.py
git commit -m "feat(FR-06): define citation events and quote windows"
```

---

## Task 3: Evidence API, message persistence and chunk detail

**Files:**
- Create: `app/backend/services/evidence.py`
- Create: `app/backend/routers/evidence.py`
- Modify: `app/backend/models.py`
- Modify: `app/backend/main.py`
- Test: `tests/test_evidence_api.py`
- Modify: `tests/test_m1_e2e.py`

**Interfaces:**
- Consumes: `search()`, `evidence_state()`, `citation_event()`, JWT current user and DB.
- Produces:
  - `create_evidence_result(conn, workspace_id, user_id, question, top_k, now) -> EvidenceResponse`.
  - `POST /api/workspaces/{wid}/evidence`.
  - `GET /api/chunks/{chunk_id}`.

- [x] **Step 1: Write failing API tests**

Use the existing E2E helpers and uploaded `page7.pdf`.

```python
response = client.post(
    f"/api/workspaces/{workspace_id}/evidence",
    headers=headers,
    json={"question": "第 7 页规则是什么？", "top_k": 8},
)
self.assertEqual(response.status_code, 200)
body = response.json()
self.assertEqual(body["state"], "kb")
self.assertGreaterEqual(len(body["citations"]), 1)
self.assertEqual(body["citations"][0]["page"], 7)
self.assertLessEqual(len(body["citations"]), 4)
self.assertLessEqual(
    len(body["citations"][0]["quote"]),
    CITATION_QUOTE_MAX_CHARS,
)

chunk = client.get(
    f"/api/chunks/{body['citations'][0]['chunk_id']}",
    headers=headers,
)
self.assertEqual(chunk.status_code, 200)
self.assertEqual(chunk.json()["page"], 7)
self.assertTrue(chunk.json()["text"])
```

Add assertions:

- another tenant receives 404 for the chunk;
- the stored `messages` table contains one user and one assistant row;
- `citations` rows equal the returned KB citations;
- an outside-knowledge question returns `state=none`, empty citations and an assistant message;
- `top_k=1` returns at most one citation.

- [x] **Step 2: Run and verify failure**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_evidence_api.py -v
```

Expected: FAIL with missing router/endpoint.

- [x] **Step 3: Implement evidence orchestration**

The service must:

1. Validate workspace belongs to the user.
2. Call `search()` and `evidence_state()` without web/model.
3. Build at most `min(PROMPT_TOP_N, top_k)` citation events.
4. In one transaction insert the user message and assistant message.
5. For KB, insert citation rows with `score=score_norm`, exact page and full-chunk quote.
6. Return `message_id`, `state`, citations.

- [x] **Step 4: Implement chunk detail**

Join `chunks`, `documents` and `workspaces`, filter by `documents.status='ready'`
and the authenticated tenant. Return 404 `not_found` otherwise.

- [x] **Step 5: Run focused and adjacent tests**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_evidence_api.py tests\test_m1_e2e.py -v
```

Expected: PASS.

- [x] **Step 6: Commit**

```powershell
git add app/backend/services/evidence.py app/backend/routers/evidence.py app/backend/models.py app/backend/main.py tests/test_evidence_api.py tests/test_m1_e2e.py
git commit -m "feat(FR-06): add evidence bridge and chunk detail"
```

---

## Task 4: Three-column evidence interface

**Files:**
- Modify: `app/web/index.html`
- Modify: `app/web/app.js`
- Modify: `app/web/style.css`
- Create: `web/i18n/zh.json`
- Create: `web/i18n/en.json`
- Modify: `app/backend/static_routes.py`
- Test: `tests/test_frontend_assets.py`

**Interfaces:**
- Consumes: `/api/auth/*`, `/api/workspaces`, upload/job APIs and `/evidence`.
- Produces: left workspace/document rail, center question/result rail, right exact-evidence rail.

- [x] **Step 1: Write failing asset contract tests**

Test the served home page contains these stable IDs:

```text
workspace-list
document-list
upload-form
question-form
answer-state
citation-list
evidence-title
evidence-meta
evidence-text
```

Test `/i18n/zh.json` is public, parses as JSON and contains keys used by `app.js`.
Test `app.js` source contains no `innerHTML`; this is a security regression assertion,
not a replacement for browser behavior testing.

- [x] **Step 2: Run and verify failure**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_frontend_assets.py -v
```

Expected: FAIL on missing IDs/i18n.

- [x] **Step 3: Implement the three-column shell**

Left rail:

- register/login forms;
- workspace list and create form;
- document list, upload form and terminal status.

Center rail:

- question form;
- `answer-state` with green `kb`, blue `web-not-available`, gray `none`;
- citation chips numbered from `n`;
- fixed fallback text for KB because M2 has no model.

Right rail:

- `evidence-title`, `evidence-meta`, `evidence-text`;
- selecting a chip fetches `/api/chunks/{chunk_id}`;
- highlighed chunk offsets are shown as `char_start–char_end`.

- [x] **Step 4: Enforce safe rendering**

All values use `textContent` or `replaceChildren()` with text nodes.
No template string is assigned to `innerHTML`.

- [x] **Step 5: Run asset tests and manual browser check**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_frontend_assets.py tests\test_evidence_api.py -v
```

Manual:

1. Register and create a workspace.
2. Upload `page7.pdf`.
3. Ask the page-7 question.
4. Click the citation chip.
5. Confirm the right panel shows `page 7`, chapter and full chunk text.

- [x] **Step 6: Commit**

```powershell
git add app/web/index.html app/web/app.js app/web/style.css app/backend/static_routes.py web/i18n tests/test_frontend_assets.py
git commit -m "feat(FR-06): add exact-evidence workspace UI"
```

---

## Task 5: Citation-based evaluation and immediate 45-case rerun

**Files:**
- Modify: `tools/run_eval.py`
- Modify: `tests/test_eval_tool.py`
- Modify: `evaluation/precheck.md`
- Modify: `evaluation/report.md`

**Interfaces:**
- Consumes: `citation_event()` and full `SearchCandidate.text`.
- Produces: report citations using the same DTO as API/SSE; keyword gate always uses full text.

- [x] **Step 1: Write failing evaluation assertions**

Add tests that evaluate one known KB case and assert:

```python
self.assertEqual(citation["page"], expected_page)
self.assertLessEqual(len(citation["quote"]), CITATION_QUOTE_MAX_CHARS)
self.assertTrue(chunk_has_keyword)
```

- [x] **Step 2: Run and verify failure**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_eval_tool.py -v
```

Expected: FAIL while the tool still builds ad-hoc quote/citation values.

- [x] **Step 3: Replace report citation construction**

Use `citation_event()` for first citation and all top-N citation data.
Keep `candidate.text` available internally for `chunk_has_keyword`.
Do not use `quote` to decide keyword success.

- [x] **Step 4: Immediately run the full frozen set**

```powershell
app\.venv\Scripts\python.exe tools\run_eval.py
```

C3 baseline acceptance:

```text
answer hit rate >= 0.90
negative none rate == 1.00
overall state accuracy >= 0.93
negative_max < RAG_COVERAGE_IDF_MIN
```

First-citation accuracy is recorded as an observation at C3. At this point it may remain
`0.933`; `study-06` is an exact-coverage tie resolved by BM25, while `study-08` requires
the CHG-gated DOCX experiment. The final `>=0.95` gate is evaluated at C4/C5.

If `negative_max` reaches or exceeds `0.40`, stop and create a `CHG` before changing
chunk, section, tokenization, SQL or thresholds.

- [x] **Step 5: Run tests and commit**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_eval_tool.py -v
git add tools/run_eval.py tests/test_eval_tool.py evaluation/precheck.md evaluation/report.md
git commit -m "test(AC-22): evaluate canonical citation events"
```

---

## Task 6: Diagnose and record study-06 first-citation tie

**Files:**
- Create: `tests/test_study06_diagnosis.py`
- Create: `docs/reports/m2-study06-diagnosis.md`

**Interfaces:**
- Consumes: frozen study corpus, real parser/chunker/index/search stack.
- Produces: fixed diagnosis of the only non-DOCX first-citation miss.

- [x] **Step 1: Codify the diagnosis**

Create a test that ingests the frozen study corpus through `_ingest_corpus()` and asserts:

```python
candidates = search(conn, "eval-study", question, DEFAULT_TOP_K)
pdf = next(
    item
    for item in candidates
    if item.document_name == "课程大纲.pdf" and item.page_no == 3
)
xlsx = next(
    item
    for item in candidates
    if item.document_name == "成绩构成.xlsx" and item.page_no == 1
)
self.assertAlmostEqual(pdf.coverage_idf, xlsx.coverage_idf)
self.assertEqual(pdf.hits, xlsx.hits)
self.assertLess(pdf.bm25_score, xlsx.bm25_score)
self.assertEqual(candidates[0].document_name, "课程大纲.pdf")
```

Also assert the XLSX candidate is within `PROMPT_TOP_N`, so retrieval hit is already true;
only the first citation ordering differs.

- [x] **Step 2: Record the explicit options**

`m2-study06-diagnosis.md` must compare:

1. No retrieval change: accept 29/30 after DOCX repair if `study-08` becomes a hit.
2. Change BM25 tie ordering: rejected because it conflicts with ADR-019 and has no
   product-neutral basis.
3. Add XLSX sheet names to FTS: rejected because the question terms already occur in table
   text, the tied PDF is genuine evidence, and adding section tokens changes the calibrated
   `token_df`/negative boundary.
4. Change frozen questions/targets: rejected unless a separate corpus `CHG` is approved.

Choose option 1 for the M2 implementation baseline. If Task 7 does not raise
first-citation accuracy to `>=0.95`, M2 stops and requires a new retrieval `CHG`; no silent
ranking change is allowed.

- [x] **Step 3: Run diagnosis test**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_study06_diagnosis.py -v
```

Expected: PASS and output/record documents the exact tie.

- [x] **Step 4: Commit**

```powershell
git add tests/test_study06_diagnosis.py docs/reports/m2-study06-diagnosis.md
git commit -m "docs(AC-22): diagnose study-06 citation tie"
```

---

## Task 7: CHG-gated DOCX short-section merge

**Files:**
- Create: `docs/changes/CHG-20261201-10.md`
- Create: `docs/adr/0023-docx-short-section-merge.md`
- Modify: `docs/spec/OPC实现基准文档.md`
- Modify: `docs/adr/README.md`
- Modify: `app/backend/services/chunker.py`
- Modify: `app/backend/services/parse_queue.py`
- Modify: `tools/run_eval.py`
- Create: `tests/test_docx_chunk_merge.py`
- Modify: `tests/test_chunker.py`

**Interfaces:**
- Produces: `build_chunks(parsed, merge_short_sections: bool = False)`.
- DOCX ingestion/evaluation call with `merge_short_sections=True`; PDFs and other formats
  keep `False`.

- [x] **Step 1: Record the baseline and write the CHG**

The CHG must state:

- `study-08` and `create-03` fail at M1 because DOCX sections are fragmented.
- Proposed rule: on page 1 only for DOCX, merge adjacent short chunks when both are
  `<CHUNK_MIN_CHARS`, their Markdown ranges are contiguous after the two-character separator,
  and the merged text is `<=CHUNK_MAX_CHARS`.
- Merged `section` is the two section names joined by `；`.
- The experiment is rejected unless the next full 45-case run passes all M2/G3 gates.

- [x] **Step 2: Write failing merge tests**

```python
def test_docx_short_sections_merge_when_enabled(self):
    builder = ParsedBuilder()
    builder.heading("目标", 1)
    builder.text("短目标。", 1, "目标")
    builder.heading("读者", 1)
    builder.text("短读者。", 1, "读者")
    parsed = builder.finish(1, [])

    chunks = build_chunks(parsed, merge_short_sections=True)

    self.assertEqual(len(chunks), 1)
    self.assertEqual(chunks[0].section, "目标；读者")
    self.assertIn("短目标。", chunks[0].text)
    self.assertIn("短读者。", chunks[0].text)
    self.assertEqual(
        parsed.markdown[chunks[0].char_start : chunks[0].char_end],
        chunks[0].text,
    )
```

Add another test asserting default `build_chunks(parsed)` keeps two chunks.

- [x] **Step 3: Run and verify failure**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_docx_chunk_merge.py -v
```

Expected: FAIL because `merge_short_sections` is not supported.

- [x] **Step 4: Implement the scoped merge**

Keep existing page/section grouping unchanged. After ordinary chunks are built, merge only
adjacent chunks satisfying the exact CHG rule. Never cross page boundaries. Never merge a
table exceeding `CHUNK_MAX_CHARS`.

Set `tokens=len(jieba.lcut_for_search(merged_text))`.

- [x] **Step 5: Propagate the DOCX flag**

In `parse_queue.process_document_job`, derive extension from `documents.path` and pass
`merge_short_sections=(extension == "docx")`.
In `tools/run_eval.py`, pass the same flag from the corpus file suffix.

- [x] **Step 6: Immediately rerun all 45 cases**

```powershell
app\.venv\Scripts\python.exe tools\run_eval.py
```

Required:

```text
answer_hit_rate >= 0.90
negative_none_rate == 1.00
first_citation_accuracy >= 0.95
state_accuracy >= 0.93
negative_max < 0.40
```

If any condition fails, mark CHG-10 rejected, revert the behavioral code and retain the
failed report as evidence. Do not tune thresholds to rescue the experiment.

- [x] **Step 7: Run tests and commit**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_docx_chunk_merge.py tests\test_chunker.py tests\test_eval_tool.py -v
git add docs/changes/CHG-20261201-10.md docs/adr/0023-docx-short-section-merge.md docs/spec/OPC实现基准文档.md docs/adr/README.md app/backend/services/chunker.py app/backend/services/parse_queue.py tools/run_eval.py tests/test_docx_chunk_merge.py tests/test_chunker.py evaluation/report.md
git commit -m "feat(FR-04): evaluate DOCX short-section merge"
```

---

## Task 8: AC-19 deletion across evidence tables

**Files:**
- Modify: `app/backend/routers/workspaces.py`
- Modify: `tests/test_workspaces.py`
- Create: `tests/test_m2_formats.py`

**Interfaces:**
- Consumes: all workspace-owned tables.
- Produces: deletion with no orphan rows, preserving current DB-first/file-cleanup semantics.

- [x] **Step 1: Extend the failing deletion test**

Before deletion, insert:

- one message with user and assistant rows;
- one citation;
- one `web_source`;
- one summary;
- one share;
- one API token;
- one usage event.

After deletion assert each workspace-scoped table has zero rows and `workspaces` itself is gone.

- [x] **Step 2: Run and verify failure**

```powershell
app\.venv\Scripts\python.exe -m unittest tests.test_workspaces.WorkspaceTest.test_delete_workspace_with_documents_cleans_db_and_files -v
```

Expected: FAIL on foreign-key protection for at least one evidence table.

- [x] **Step 3: Implement ordered deletion**

Inside one transaction delete, in order:

```text
citations
web_sources
messages
summaries
shares
api_tokens
usage_events where workspace_id
chunks_fts
chunks
jobs
documents
token_df
workspaces
```

Keep file cleanup after commit.

- [x] **Step 4: Run tests and commit**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_workspaces.py -v
git add app/backend/routers/workspaces.py tests/test_workspaces.py
git commit -m "fix(AC-19): delete evidence tables with workspaces"
```

---

## Task 9: Seven-format ready E2E

**Files:**
- Create: `tests/test_m2_formats.py`

- [x] **Step 1: Upload each fixture through the real HTTP API**

Upload one file each:

```text
page7.pdf
policy.docx
jobs.xlsx
notes.csv
deck.pptx
plain.txt
notes.md
```

Poll every job to a terminal state and assert every job/document is `ready`.
Assert `page_count`:

```text
page7.pdf = 8
deck.pptx = 3
other formats = 1
```

Fetch chunks for each document and assert at least one chunk and that no chunk crosses
document page count.

- [x] **Step 2: Run and commit**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_m2_formats.py -v
git add tests/test_m2_formats.py
git commit -m "test(AC-04): verify all M2 formats end to end"
```

---

## Task 10: M2 gate and status

**Files:**
- Create: `docs/reports/m2-gate.md`
- Modify: `README.md`
- Modify: `docs/features/xunwen-p0/README.md`

**Interfaces:**
- Consumes: all M2 tasks and reports.
- Produces: reproducible M2 evidence and updated milestone status.

- [x] **Step 1: Run all tests**

```powershell
app\.venv\Scripts\python.exe -m unittest discover -s tests -v
app\.venv\Scripts\python.exe -m unittest tools\validate_fixtures.py tools\validate_corpus.py tools\validate_evaluation.py -v
```

Expected: all PASS.

- [x] **Step 2: Run final full evaluation**

```powershell
app\.venv\Scripts\python.exe tools\run_eval.py
```

Record:

- answer hit rate;
- negative none rate;
- first citation target accuracy;
- state accuracy;
- answer minimum / negative maximum;
- DOCX state after CHG-10;
- study-06 tie decision and residual first-citation risk;
- seven-format E2E result;
- test counts.

- [x] **Step 3: Write `m2-gate.md`**

Record exact commit, commands, counts, AC-04/05/19/22 evidence, CHG-10 outcome,
the `/evidence` lifecycle decision, residual risks and exact unmerged items.

- [x] **Step 4: Update status only after all gates pass**

README and feature track use:

```text
M2 complete, M3 not started
```

Do not claim full P0 completion.

- [x] **Step 5: Commit**

```powershell
git add docs/reports/m2-gate.md README.md docs/features/xunwen-p0/README.md
git commit -m "docs(M2): record evidence-loop gate"
```

---

## Plan Self-Review

- **Spec coverage:** FR-03 is retained from M1 and covered by AC-04; FR-06 is implemented
  through canonical citations, chunk detail and the right panel; AC-05 is covered by exact
  chunk offsets; AC-19 covers all workspace tables; AC-22 uses citation full text.
- **Explicit exclusions:** no model, SSE, web search, sharing, summaries, API Tokens or
  OpenAI compatibility in M2.
- **Threshold risk:** every behavior change that can alter chunks or hits is followed by an
  immediate full 45-case run; the `negative_max=0.391` boundary is recorded as a hard warning.
- **DOCX issue:** CHG-10 is a gated experiment, never a silent chunking change.
- **Type consistency:** `CitationEvent`, `quote_window()`, `citation_event()` and
  `build_chunks(parsed, merge_short_sections=False)` are named consistently across tasks.
- **Gate ordering:** C3 records the 0.933 page observation without blocking; C3.5 fixes the
  study-06 diagnosis; C4 alone evaluates the 0.95 page gate after CHG-10.
