# Data Ingestor Constitution

## Core Principles

### I. Source-Contract-First Integration

Every data source is integrated against an explicit, written producer contract, referenced rather than duplicated. The ingestor consumes the contract of record published by the producing repository; it never guesses field semantics, never reimplements producer behavior, and pins an exact producer reference before integration code lands. Where a producer contract is unavailable or ambiguous, integration work stops and the gap is escalated rather than papered over.

### II. Schema-Validated Ingestion Boundaries

Data crosses into the ingestor only through validated boundaries. Payload shapes, envelopes, pagination, and error codes are checked against explicit schemas or contract definitions at the ingestion edge, and malformed input is rejected with an actionable finding instead of being silently coerced. Internal components trust only what a boundary has validated.

### III. Test-First

Automated tests exist before the behavior they verify. A change to ingestion, transformation, or boundary behavior arrives with a failing-then-passing test that encodes the contract, and the full gate set stays green. Verification is automated wherever automation can establish compliance; manual checks are the fallback, not the default.

### IV. Simplicity and Observability

The simplest sufficient design wins; speculative abstraction, configuration, and dependencies are not added ahead of demonstrated need. Runtime behavior is observable: failures surface with enough context (what was rejected, where, and why) to diagnose without re-deriving state, and no failure mode is silently suppressed.

### V. Synthetic Data Only

All committed example values, fixtures, identities, serials, coordinates, telemetry, and configuration are synthetic or openly licensed demo content. Real credentials, client-identifying data, and production telemetry never enter the repository, in any file, at any time.

### VI. Bootstrap Carries No Ingestion Behavior

This repository's bootstrap establishes governance, gates, and scaffold only. Ingestion pipelines, storage, HTTP clients, schedulers, queues, and production data sources are introduced solely by reviewed features that start from the documented first-source boundary; the setup itself must pass verification with every datasource offline.

## Constraints

- Repository governance follows the Data Sardines Agent Operating Guidelines pinned in [AGENTS.md](../../AGENTS.md) at v1.2.0; the local addendum in `agents-addendum.md` adds repository detail only.
- The first data source is the deterministic mock datasource published by `datasardines/data-producer`, documented by canonical reference in `README.md` and never vendored or started by this repository's checks.
- Quality, security, and documentation gates run on every proposed change; a failing, skipped, or missing required check blocks integration.

## Governance

This constitution governs product principles for data-ingestor. It is subordinate to the pinned Data Sardines Agent Operating Guidelines: on any conflict, the standard prevails, and this constitution is corrected in the same change rather than maintained as a competing copy. Amendments to this document are proposed as reviewed changes, state their rationale, and bump the version below using semantic versioning: MAJOR for principle removals or incompatible changes, MINOR for new principles or material expansions, PATCH for clarifications. Dependents that cite an amended principle are updated in the same change.

**Version**: 1.0.0 | **Ratified**: 2026-12-27 | **Last Amended**: 2026-12-27
