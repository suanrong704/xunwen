# ADR-016: Page-Bounded Chunks

**Status:** Accepted  
**Date:** 2026-11-30

## Context

Evidence-first citations depend on a chunk's `page_no`. Merging short
structural blocks across pages or sections would move evidence into an earlier
page and make page-level validation unreliable.

## Decision

Treat page boundaries as hard chunk boundaries. Within one page, aggregate
same-section sentences toward `CHUNK_MIN_CHARS`. If a short block still cannot
reach the minimum, keep it independent and record `short_chunk` in parse
metadata rather than merging across a section or page.

## Consequences

Some chunks will be shorter than `CHUNK_MIN_CHARS`. AC-22 observes short-chunk
frequency and requires M1/M2 retrieval evaluation to confirm that the resulting
coverage distribution remains separable. Page correctness takes precedence
over uniform chunk length.

