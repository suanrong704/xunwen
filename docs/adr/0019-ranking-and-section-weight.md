# ADR-019: Deterministic Ranking and Deferred Section Weight

**Status:** Accepted  
**Date:** 2026-11-30

## Context

Exact coverage ties must not depend on database or filesystem order. The
current page section value is a test proxy, not a parser-derived chunk field,
and a `1.5` multiplier had no net benefit on the frozen set.

## Decision

Use `SECTION_TITLE_IDF_WEIGHT=1.0` in P0. Rank candidates by:

1. `coverage_idf` descending.
2. `hits` descending.
3. BM25 score ascending.
4. Document name ascending.
5. Page number ascending.

Revisit section weighting only after real chunker section extraction exists and
is calibrated on the frozen evaluation set.

## Consequences

First-citation ordering is deterministic. Section weighting remains documented
as a future option but is not active in P0.

