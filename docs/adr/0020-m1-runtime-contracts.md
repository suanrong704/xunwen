# ADR-020: M1 Runtime Contracts

**Status:** Accepted  
**Date:** 2026-12-01

## Context

Tests need injectable application settings, deterministic serial parsing, and
stable public contracts for health and worker execution.

## Decision

Use `create_app(settings)` with lifespan-owned resources. Start one worker
thread that owns one subprocess at a time. Expose public `GET /health`. Use HS256
claims `sub`, `tenant_id`, `exp`, and pass worker input as one JSON argument.

## Consequences

Application state does not bind to production paths at import time. Queue and
subprocess behavior can be tested with deterministic fakes. No evaluation
artifact is modified by this decision.

