# ADR-015: Deterministic Lookup Normalization

**Status:** Accepted  
**Date:** 2026-11-29

## Context

The P0 retrieval path must treat technical identifiers consistently without
collapsing distinct dates, decimal numbers, or percentages. `jieba` also emits
numeric separators and punctuation as separate tokens when given raw text.

## Decision

Normalize lookup text in this order:

1. Unicode NFKC.
2. Unicode case folding.
3. Normalize full-width spaces and collapse whitespace.
4. Remove `-` only when it joins a Latin letter and a digit.
5. Leave digit-to-digit hyphens, decimal points, and percent signs unchanged.

Use the committed `zh_stopwords.txt` for multi-character stopwords and
`token_rules.json` for explicit single-character stopwords.

## Consequences

`GPT-4`, `gpt4`, and full-width `ＧＰＴ４` normalize to the same lookup form.
`2025-2026`, `3.14`, and `50%` remain distinguishable. Any later change to this
algorithm must update the specification, tests, and evaluation report together.
