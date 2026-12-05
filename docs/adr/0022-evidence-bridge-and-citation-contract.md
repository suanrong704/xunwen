# ADR-0022: Evidence Bridge And Citation Contract

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

M2 needs a no-model evidence flow before M3 introduces SSE. Citation display and AC-22
keyword checks also need one source of truth. Keeping full chunk text inside every citation
event would inflate event payloads and duplicate storage.

## Decision

`POST /api/workspaces/{wid}/evidence` is the supported non-streaming evidence interface.
It uses the same `EvidenceService`, three-state decision and citation DTO that M3 `/chat`
must use. Citation events carry metadata and a bounded quote; full text is fetched through
`GET /api/chunks/{chunk_id}` with tenant and ready-document checks.

`quote` is a deterministic excerpt for display only. AC-22 keyword gates always inspect the
full `chunks.text`.

## Consequences

The evidence flow is testable without a model or SSE. M3 adds streaming transport only.
Citation consumers must make a second request for full text. The chunk detail endpoint is
part of the supported API, not a temporary M2 shim.
