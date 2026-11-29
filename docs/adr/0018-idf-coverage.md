# ADR-018: Workspace-Scoped IDF Coverage

**Status:** Accepted  
**Date:** 2026-11-30

## Context

Raw query-token coverage is sensitive to question length and cannot distinguish
answerable pages from strong negatives on the frozen evaluation set.

## Decision

Use workspace-scoped IDF-weighted coverage for the `kb/none` gate:

```text
idf(t) = ln((chunk_count + 1) / (df(t) + 1)) + 1
coverage_idf = matched_weight / query_weight
```

A query token that matches the chunk's section title may receive a configurable
multiplier. P0 defaults that multiplier to `1.0` under ADR-019 until real
section extraction exists. Maintain document frequency in
`token_df(workspace_id, token, df, updated_at)` and update it transactionally
whenever chunks or readiness change.

## Consequences

Retrieval output remains explainable and dependency-free. The metric requires
consistent index maintenance and must be re-evaluated on real chunks after
chunking is implemented.

