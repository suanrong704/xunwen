# Evaluation Freeze Record

**Status:** Frozen  
**Freeze date:** 2026-11-30  
**Reviewer:** Product owner (human confirmation in conversation)
**Freeze commit baseline:** `2e89082`

## Frozen Inputs

| Item | Identifier |
|---|---|
| Corpus manifest | `corpus.sha256` |
| Corpus manifest SHA-256 | `8d67b656fb7762f1a12e0e9b300faca719b1f7dacb02b5107ef8323809409ba4` |
| Cases file | `cases.json` |
| Cases SHA-256 | `add71aa8f2bd1af8c2026788de95592f1be684505a00ede356b87fd177d944c7` |
| Precheck file | `precheck.json` |
| Precheck SHA-256 | `1841132db9b07fb161f54a15a849ae652d8b72446c048231b159012dab185c2a` |
| Stopwords SHA-256 | `99c79ab549d93f93531215f09182da78fc463014ad49000c52efa95f3dfbdd7d` |
| Token rules SHA-256 | `6219883d7cfc644c40b0df933e9aa9333ac677226dcb7491a16ab05114ac715a` |

The precheck digest is the canonical LF encoding. The earlier
`f60eb6f72100358bdf3834f1511f06bccf0b8b19d53eaea90422bc1326219b84` value was a
Windows CRLF-specific rendering of identical JSON content; CHG-20261201-11 records
the encoding-only correction.

Corpus contains three files in each of study, job, and create. The complete
per-file list and digest are authoritative in `corpus.sha256`.

## Frozen Evaluation Rules

- 45 questions: 15 per scenario, 5 no-answer per scenario.
- At least 3 strong negatives per scenario; measured page-level IDF labels are
  authoritative.
- One same-document cross-page question and one cross-document question per
  scenario.
- 12 precheck questions: 4 per scenario, 4 no-answer total, with XLSX/CSV table
  coverage.
- `RAG_COVERAGE_IDF_MIN=0.40`, `RAG_MIN_HITS=2`.
- `SECTION_TITLE_IDF_WEIGHT=1.0`; title weighting is deferred until a real
  parser-derived section field is available.
- Ranking: `coverage_idf` desc, `hits` desc, BM25 order score asc,
  document name after `casefold()` asc, page asc.

## Audit Results

### Page proxy

| Metric | Result |
|---|---:|
| Answer hit rate at 0.40 | 100% |
| Negative `none` rate at 0.40 | 100% |
| First citation page accuracy | 30/30 |
| Answer minimum / negative maximum | 0.408 / 0.360 |
| Separation | 0.048 |

### Approximate chunk proxy

Approximation: 400/600/80 chunk sizing without crossing a page; not M2
acceptance evidence.

| Metric | Result |
|---|---:|
| Answer hit rate at 0.40 | 97% |
| Negative `none` rate at 0.40 | 100% |
| First citation page accuracy | 30/30 |
| Answer minimum / negative maximum | 0.375 / 0.368 |
| Separation | 0.007 |

### Real section proxy

Using the specification's section convention: XLSX uses sheet names and CSV
uses an empty section.

| Metric | Result |
|---|---:|
| Answer hit rate at 0.40 | 100% |
| Negative `none` rate at 0.40 | 100% |
| First citation page accuracy | 30/30 |

## Ties

Three exact coverage ties remain: `study-06`, `job-01`, and `job-08`. Every
tied set contains an expected target, and the deterministic ranking key selects
an expected page. They represent legitimate evidence duplicated across a PDF
and a table or across two documents and are intentionally retained.

## Single-Document Observation

Using only each scenario's primary PDF:

| Scenario | Answer hit rate at 0.40 | Negative none |
|---|---:|---:|
| study | 90% | 100% |
| job | 90% | 100% |
| create | 80% | 100% |

This is recorded as RISK-15. P0 does not promise the same recall for a
single-document workspace as for the frozen multi-document workspace.

## Required Revalidation

M2 must rerun all 45 cases and the 12-question precheck on real parser and
chunker output, including `short_chunk`, real section extraction, and `token_df`
maintenance. Page and chunk proxies in this record must not replace the M2
report or final AC-22 gate.

