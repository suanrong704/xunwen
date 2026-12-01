# ADR-017: Canonical Chinese Dates

**Status:** Accepted  
**Date:** 2026-11-30

## Context

Equivalent dates occur in Chinese Word documents and ISO-formatted CSV files.
Without canonicalization, the same query can match one source form and miss the
other.

## Decision

During lookup normalization, convert `YYYY 年 M 月 D 日` to zero-padded
`YYYY-MM-DD`. Apply this conversion before tokenization and indexing so source
and query text use the same representation.

## Consequences

Chinese and ISO date forms share tokens. Other date forms remain unchanged
until explicitly specified and tested.

