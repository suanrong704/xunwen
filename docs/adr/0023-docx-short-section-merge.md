# ADR-0023: DOCX Same-Page Short-Section Merge

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

DOCX headings create many 80–300 character sections. Chunks remain page- and
section-bounded, but single-chunk IDF coverage for questions spanning nearby sections can
fall below the calibrated threshold.

## Decision

DOCX ingestion may opt into a post-chunking merge pass. It combines only contiguous,
short, same-page chunks while the merged text remains at most `CHUNK_MAX_CHARS`. The merged
section records all contributing section names. Other formats and document pages retain the
existing hard boundaries.

## Consequences

This can improve DOCX evidence recall but changes chunk count, section strings and the
negative boundary. It remains experimental until the full frozen evaluation passes.
