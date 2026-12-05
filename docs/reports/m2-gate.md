# M2 Evidence-Loop Gate Report

- **Status:** FUNCTIONALLY COMPLETE; AC-22 RELEASE GATE FAILED
- **Verified runtime/evidence commit:** `910db3e`
- **Verified date:** 2026-12-01

This report records runtime and browser evidence collected at `910db3e`, with the
evaluation gate corrected by CHG-12 on 2026-12-05. No frozen input or retrieval ranking
was changed by that correction. CHG-13 adds zero-token draft handling after that
runtime snapshot; it also leaves frozen inputs and ranking unchanged.

## Scope

M2 delivers the no-model evidence loop:

- FR-03 all seven upload formats through the real parser/index stack.
- FR-06 canonical citation events, exact chunk lookup and the right evidence panel.
- AC-04, AC-05 and AC-19. AC-22 was evaluated but did not pass.
- Punctuation-only and emoji-only chunk drafts are skipped without invalidating valid
  content.
- No SSE, model generation, web search, sharing, summaries, API Tokens or OpenAI endpoint.

## Tests

```text
app\.venv\Scripts\python.exe -m unittest discover -s tests -v
Ran 92 tests: PASS

app\.venv\Scripts\python.exe -m unittest tools\validate_fixtures.py tools\validate_corpus.py tools\validate_evaluation.py -v
Ran 22 tests: PASS
```

Total: 114 tests passing. The current application count includes the CHG-12 gate tests,
CHG-13 TXT/PPTX zero-token regressions and CHG-14 report-label regression.

## Acceptance Evidence

| AC | Evidence | Result |
|---|---|---|
| AC-04 | `test_m2_formats.py` uploads PDF, DOCX, XLSX, CSV, PPTX, TXT and MD through HTTP; all reach `ready`, page counts match and chunk pages stay in range | PASS |
| Index robustness | `test_empty_token_formats.py` keeps valid TXT/PPTX chunks around punctuation/emoji, records `empty_text_chunk_skipped`, and maps all-punctuation TXT to `empty_text` | PASS |
| AC-05 | `/evidence` returns a p7 citation for `page7.pdf`; `/api/chunks/{id}` returns the exact full chunk with `char_start/char_end`; browser click shows p7 and `666–765` | PASS |
| AC-19 | Workspace deletion removes documents, jobs, chunks, FTS, token_df, messages, citations, web sources, summaries, shares, API tokens and usage events | PASS |
| AC-22 | Four criteria pass; delivered first citation is 28/30 = 0.933, below 0.95 | FAIL |

## Frozen Inputs

| Item | SHA-256 |
|---|---|
| `cases.json` | `add71aa8f2bd1af8c2026788de95592f1be684505a00ede356b87fd177d944c7` |
| `precheck.json` canonical LF | `1841132db9b07fb161f54a15a849ae652d8b72446c048231b159012dab185c2a` |
| `zh_stopwords.txt` | `99c79ab549d93f93531215f09182da78fc463014ad49000c52efa95f3dfbdd7d` |
| `token_rules.json` | `6219883d7cfc644c40b0df933e9aa9333ac677226dcb7491a16ab05114ac715a` |

CHG-11 records the LF normalization. The earlier precheck `f60eb6…` digest was a
CRLF-specific byte rendering of identical JSON content.

## M1 Precheck

| Metric | Result |
|---|---:|
| Questions | 12 |
| Answer hit rate | 1.000 |
| Negative `none` rate | 1.000 |
| State accuracy | 1.000 |
| First citation target accuracy | 0.875 |
| Answer minimum / negative maximum | 0.524 / 0.286 |

The M1 precheck gate remains true. First-citation accuracy is observational in this
precheck.

## Full 45-Case M2/G3

File: `evaluation/report.md`

| Metric | Result |
|---|---:|
| Answer hit rate | 0.967 |
| Negative `none` rate | 1.000 |
| State accuracy | 0.978 |
| First delivered citation / all answerable (AC-22) | 28/30 = 0.933 |
| First internal candidate / all answerable (observation) | 29/30 = 0.967 |
| First citation / KB-only questions (observation) | 28/29 = 0.966 |
| Answer minimum / negative maximum | 0.319 / 0.367 |
| Negative p95 | 0.345 |

M2 five-condition gate: **FAIL**.

The report now has `Gate applies:true`, `Gate passed:false`. Unfiltered evaluation applies
answer hit `>=90%`, negative none `100%`, delivered first citation `>=95%`, state
accuracy `>=93%` and `negative_max < 0.40`.

The internal candidate count includes `study-08`: it returns `none` and therefore emits
no citation, although its best internal candidate is on an expected DOCX page. The
KB-only `28/29` row removes that failed case from both numerator and denominator and is
not an AC-22 substitute. The required denominator remains all 30 answerable questions.

```powershell
app\.venv\Scripts\python.exe tools\run_eval.py
# Expected: write evaluation/report.md, then exit 1 for the failed AC-22 gate.
```

## Retrieval Observations

- CHG-10 DOCX same-page short-section merge reduced corpus chunks from 61 to 44.
- `create-03` now returns KB evidence from `内容策划案.docx p1`.
- `study-08` remains `none`: its answer spans DOCX and XLSX, while the gate scores
  one chunk at a time and does not union hits across chunks.
- `study-06` has an exact coverage/hit tie:
  - PDF p3: coverage `0.701520`, hits `5`, BM25 `-7.277580`;
  - XLSX p1: coverage `0.701520`, hits `5`, BM25 `-6.248398`.
  ADR-019 therefore puts PDF p3 first. The XLSX target is in the top-N and supplies
  the requested weight and submission time.

## M3 Entry Condition

Before generated text is accepted in M3, citation assembly must use the full
top-N evidence set rather than assuming the first citation alone contains every
requested fact. For `study-06`, generation must use the XLSX p1 citation for the
weight and submission time; it must not infer those values from the generic PDF
p3 paragraph.

## Browser Evidence

At 1440×900 and a narrow responsive viewport:

1. Registered a local test account.
2. Created a workspace.
3. Uploaded `page7.pdf` and observed `ready · 8p`.
4. Asked the page-7 question and observed `知识库命中`.
5. Clicked citation `[1] page7.pdf p7`.
6. The right panel showed page 7, section and exact text; character range was
   `666–765`.

The desktop layout showed three columns without overlap; the narrow layout stacked
the three regions in a readable order. All values rendered via safe text APIs.

## Known Risks

- `study-06` first citation is less specific than its second XLSX citation.
- `study-08` remains a cross-document false negative.
- PPTX or other parser output may contain punctuation-only or emoji-only drafts; they
  are skipped with a metadata warning and do not occupy chunk sequence numbers.
- Single-document workspace recall is not promised equal to the three-document
  evaluation workspace.
- M3 has not started; SSE, generation, citation-number cleanup and three-state
  streaming are still pending.

## Approved M3 Deviation

The product owner explicitly selected continued M3 development without parameter,
frozen-question or ranking changes. This accepts a visible milestone deviation only;
it is not P0 acceptance and does not waive AC-22 at G3/release.

The evaluation corpus was iteratively calibrated on nine authored documents. Its
0.033 coverage margin, 54 stopword lines and identical `RAG_MIN_HITS=1/2/3` results are
sample-specific observations, not proof of generalization. Before the final defense,
use an independent person's real course material for a 10–15 question sample-outside
check; do not alter the frozen set to make that check pass.

## Verdict

M2 evidence-loop functionality is complete, but the AC-22 release gate fails at 93.3%.
M3 may proceed under the recorded deviation above. This is not full P0 completion.
