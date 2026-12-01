# M1 Gate Report

- **Status:** PASS
- **Runtime and evidence commit:** `5ff6819`
- **Verified date:** 2026-12-01

This report records evidence collected at `5ff6819`. The report and status
updates are a later documentation-only commit and do not change runtime code,
frozen corpus, `cases.json`, or `precheck.json`.

## Runtime

| Item | Version / Value |
|---|---|
| Python | 3.13.6 |
| SQLite | 3.50.4 |
| FTS5 | Enabled |
| jieba | 0.42.1 |
| Migration | `PRAGMA user_version=2` |
| Web | FastAPI + Uvicorn, factory app |
| Parser | One serialized subprocess |

## Acceptance Coverage

| AC | Evidence | Result |
|---|---|---|
| AC-01 / AC-02 | Register/login, JWT tenant isolation, workspace tests | PASS |
| AC-03 | Upload, 50 MB boundary, allowlist and job state tests | PASS |
| AC-04 | Seven parser formats, page counts, chunks and UTF-8 tests | PASS |
| AC-06 | Scanned multi-page/single-page PDFs fail `ocr_required`; zero chunks fail `empty_text` | PASS |
| AC-20 | Serialized worker, timeout mapping, restart recovery and `max_active=1` | PASS |
| AC-22 M1 precheck | Frozen 12-question execution: gate true | PASS |

## Commands And Test Counts

```text
app\.venv\Scripts\python.exe -m unittest discover -s tests -v
Ran 71 tests: PASS

app\.venv\Scripts\python.exe -m unittest tools\validate_fixtures.py tools\validate_corpus.py tools\validate_evaluation.py -v
Ran 22 tests: PASS
```

Total: 93 tests passing.

## Chunk And Index Runtime

- Real corpus chunks: 61 total.
- Scenario distribution: study 22, job 20, create 19.
- Maximum text chunk: 599 characters, within `CHUNK_MAX_CHARS=600`.
- Maximum table chunk: 714 characters, within `TABLE_CHUNK_MAX_CHARS=2000`.
- Every chunk text equals its Markdown `char_start:char_end` slice.
- Page and section remain hard boundaries.
- Short same-page/same-section structures remain independent and record
  `short_chunk`.
- Small tables may join adjacent same-section text; large tables remain
  independent and split only between complete rows.
- Chunks, FTS5 and workspace `token_df` are updated in one transaction.

## M1 Precheck

File: `evaluation/precheck.md`

| Metric | Result |
|---|---:|
| Questions | 12 |
| Answer hit rate | 1.000 |
| Negative `none` rate | 1.000 |
| Overall state accuracy | 1.000 |
| First citation target accuracy | 0.875 |
| Answer minimum / negative maximum | 0.535 / 0.296 |

The precheck gate passes. First citation target accuracy is observational in M1,
not a gate. `study-06` reaches the expected XLSX target within the top-N
citations although its first citation is another valid document.

## Full 45-Case Observation

File: `evaluation/report.md`

This run uses the real parser, chunker, FTS5 index and `search()` stack. It is
diagnostic only: `subset=false`, `gate=false`.

| Metric | Result |
|---|---:|
| Answer hit rate | 0.933 |
| Negative `none` rate | 1.000 |
| Overall state accuracy | 0.956 |
| First citation target accuracy | 0.933 |
| Answer minimum / negative maximum | 0.263 / 0.391 |

At `RAG_COVERAGE_IDF_MIN=0.40`, `RAG_MIN_HITS=2`, the 45-case observation passes
the answer-hit, negative-none and overall-state release thresholds. First
citation target accuracy is 0.933, below the M2/G3 0.95 requirement, so M2 must
recalibrate and rerun.

## Known Failures And Risks

- `study-08` and `create-03` miss because docx sections become short chunks and
  their single-chunk IDF coverage is below 0.40.
- Full-set first citation target accuracy is 0.933, below the M2 0.95 target.
- Single-document workspaces are not promised the same recall as the frozen
  three-document evaluation workspace; see `RISK-15`.
- Corpus Markdown length exceeds the frozen text-character proxy by 6.9–8.7%
  because of heading markers, blank separators and table pipes. It is not used
  for gating.

## Explicit M1 Exclusions

SSE, chat generation, citation panel, sharing, API Tokens, OpenAI-compatible
endpoints, summaries, templates, style memory, web search and calculator are not
part of M1.

## Verdict

M1 core loop passes: account, tenant isolation, workspace, upload, serialized
parsing, page-bounded chunks, transactional FTS/IDF indexing, retrieval and the
frozen 12-question precheck are operational. M2 has not started.
