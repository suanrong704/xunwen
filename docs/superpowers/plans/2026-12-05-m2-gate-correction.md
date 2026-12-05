# M2 Gate Correction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Report the actual M2 AC-22 result, enforce it in full evaluation runs, and allow punctuation-only chunks without failing an otherwise indexable document.

**Architecture:** Preserve the historical internal-candidate metric and add a separate delivered-citation metric. Full 45-case reports own the M2 five-condition gate and its exit status; exact precheck runs retain the M1 three-condition gate. The index filters zero-token drafts before emptiness checks and assigns database sequence numbers only to indexed chunks.

**Tech Stack:** Python 3, unittest, SQLite/FTS5, existing ParsedDocument metadata, Markdown specifications and reports.

**Spec:** `docs/spec/OPC实现基准文档.md`, `docs/spec/OPC开发流程.md`, approved review feedback in this session.

## Global Constraints

- Do not change the frozen corpus, cases, precheck list, tokenizer resources, thresholds, or deterministic ranking.
- Keep `first_target_hit` as an observation. M1 historical reports are not retroactively recalculated.
- Exit `0` means a passed gate or observational subset, `1` means a gate failure, and `2` means invalid CLI input.
- M2 is functionally complete but its release gate is not passed. Start M3 with the recorded AC-22 deviation; do not lower 95% or reorder results to hide it.
- Run inline in the current session without subagents. Every production change follows a failing regression test.

### Task 1: Correct AC-22 Accounting And Gate Status

**Files:** `tools/run_eval.py`, `tests/test_eval_tool.py`, `docs/changes/CHG-20261205-12.md`, `docs/spec/OPC实现基准文档.md`, `docs/spec/OPC开发流程.md`, `evaluation/report.md`, `evaluation/precheck.md`, `docs/reports/m2-gate.md`, `README.md`, `docs/features/README.md`, `docs/features/xunwen-p0/README.md`.

- [x] Add unit tests using real frozen evaluation rows: candidate hits `29/30`, delivered hits `28/30`, M2 gate false, and default full-run exit `1`. Add exit-code tests for invalid input and observational subsets.
- [x] Run the evaluation tests and observe the expected failures before editing production code.
- [x] Add `first_delivered_hit = state == "kb" and first_target_hit`, a delivered metric with all answerable questions as denominator, and retain candidate/KB-only observations under explicit names.
- [x] Use the delivered metric in the M2 five-condition gate. Emit `Gate applies:true/false` for gate applicability, with M1 precheck versus M2 full-run criteria and pass state. Subset reports remain observational.
- [x] Return nonzero for either failed gate; catch CLI selection/input errors and return `2`. Check the frozen-input validator and all repository wrappers for exit-code assumptions.
- [x] Record CHG-12, version the specification, update AC-22 and evaluation command semantics, and downgrade all M2 completion claims to conditional functional completion with the approved M3 deviation.
- [x] Regenerate precheck and full reports; capture the full report's expected exit `1`. Verify no frozen input digest changes.
- [x] Run application and frozen-tool suites, inspect the diff, and commit only this gate correction.

### Task 2: Skip Zero-Token Drafts Without Losing Valid Evidence

**Files:** `app/backend/services/index.py`, `app/backend/services/parse_queue.py`, `tests/test_index.py`, `tests/test_empty_token_formats.py`, `docs/changes/CHG-20261205-13.md`, `docs/spec/OPC实现基准文档.md`, `docs/reports/m2-gate.md`.

- [x] Add a failing index test with valid / punctuation-only / valid drafts. Assert two indexed chunks, `seq=[1,2]`, page preservation, ready status with null `err`, correct FTS/token_df, and one skipped draft. Add an all-zero-token test asserting `failed/empty_text` after filtering.
- [x] Add real TXT and PPTX regression inputs through parsing, chunking and indexing. Assert that both retain their valid chunks and metadata warnings without `IndexInconsistencyError`; run them before implementation and record the actual failure modes separately.
- [x] Filter drafts in `replace_document_chunks()` before the no-chunks branch. Assign contiguous sequence numbers after filtering and return an internal result containing indexed/skipped counts.
- [x] Persist `empty_text_chunk_skipped` in existing `parsed.warnings` and log only document id/count, never content. Do not add migrations or write warnings into `documents.err`.
- [x] Run focused regression tests and then all suites. Re-run full 45 cases immediately; record metrics and expected exit `1` without treating this fix as AC-22 remediation.
- [x] Document the behavior and known spec-drift backlog separately. Commit the focused fix, leaving `main` untouched pending review.
