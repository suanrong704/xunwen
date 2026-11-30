# ADR-021: JWT Scope and Tenant Assertion

**Status:** Accepted  
**Date:** 2026-12-01

## Context

Public pages and static assets must remain accessible without login. Tenant
authorization must not trust a client-visible claim on its own.

## Decision

Apply JWT middleware only to `/api/*`, excluding registration, login, public
share endpoints and OpenAI token endpoints. Resolve users by `sub`, check active
status, and require the claim `tenant_id` to equal the user's persisted tenant.
Use only the persisted tenant for SQL filtering.

## Consequences

API auth failures are centralized at 401 `unauthorized`. Public pages are
available without credentials, and a correctly signed token with a forged
tenant claim is rejected.

