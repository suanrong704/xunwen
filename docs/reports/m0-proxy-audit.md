# M0 Retrieval Proxy Audit

**Date:** 2026-11-30  
**Status:** Pre-freeze observation, not M1/M2 acceptance evidence

## Configuration

- `RAG_COVERAGE_IDF_MIN=0.40`
- `RAG_MIN_HITS=2`
- `SECTION_TITLE_IDF_WEIGHT=1.0`
- Ranking: `coverage_idf` desc, `hits` desc, BM25 asc, document name asc, page asc

## Page Proxy

| Metric | Result |
|---|---:|
| Answer minimum coverage | 0.408 |
| Negative maximum coverage | 0.360 |
| Separation | 0.048 |
| Answer hit rate at 0.40 | 100% |
| Negative none rate at 0.40 | 100% |
| First citation page accuracy | 30/30 |

Three exact coverage ties remain (`study-06`, `job-01`, `job-08`). Every tied
set contains an expected target, and deterministic tie-breaking selects an
expected page. These are legitimate multi-source retrievals, so removing them
by overfitting the questions would reduce coverage rather than improve quality.

## Approximate Chunk Proxy

Approximation: 400/600/80 chunk sizing without crossing page boundaries.

| Metric | Result |
|---|---:|
| Answer minimum coverage | 0.375 |
| Negative maximum coverage | 0.368 |
| Separation | 0.007 |
| Answer hit rate at 0.40 | 97% |
| Negative none rate at 0.40 | 100% |
| First citation page accuracy | 30/30 |

This narrow margin is an observation only. The real chunker must rerun AC-22
after parser, chunking, section extraction, and `token_df` maintenance exist.

## Single-Document Workspaces

Using each scenario's primary PDF only:

| Scenario | Answer hit rate at 0.40 | Negative none rate |
|---|---:|---:|
| study | 90% | 100% |
| job | 90% | 100% |
| create | 80% | 100% |

Cross-document and non-primary-file questions are expected to miss in this
proxy. The threshold remains calibrated on the frozen three-document workspace;
single-document recall variance is tracked as `RISK-15`.

## Deferred Items

- Real chunker output is not available in M0.
- Real parser-derived `section` values are not available in M0.
- M2 must rerun full 45-case evaluation on actual chunks and update the report.

