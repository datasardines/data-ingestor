# Phase 1 Data Model: Ingestor Workflow Bootstrap

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Date**: 2026-12-27

This feature introduces no product runtime data. Its "data" is repository state: governed files, pins, records, and entries. Each entity below lists fields, validation rules enforced by committed checks, and state transitions where applicable. Validation authority is cited so implementers know which gate owns each rule.

## 1. Root Agent Guide (`AGENTS.md`)

**Purpose**: Repository entry point; carries the pinned standard inside managed markers and the product-specific local region outside them.

| Field / region | Content | Validation |
|---|---|---|
| H1 | Exactly one: `# data-ingestor Agent Guide` (kit template renders `{{PRODUCT_NAME}}`) | `check-docs.py`: h1-count = 1 |
| Local region (above markers) | Standard-version line, product summary, stack line, gate/command pointers, addendum link — all evidence-backed, zero placeholders, no local H2/H3 | `check-docs.py` heading set; placeholder scan (quickstart); context budget |
| Begin marker | `<!-- BEGIN datasardines:standard v1.2.0 -->` | kit `check`: marker rules |
| Managed block | Rendered standard v1.2.0 (H2 `Agent Operating Guidelines`, 11 H3 sections, unique clause IDs, canonical blob links) | `check-docs.py` h2-list/h3-list/clause-area/clause-duplicate; kit block hash |
| End marker | `<!-- END datasardines:standard -->` | kit `check` |

**State transitions**: `absent → initialized (fresh) → local region completed → valid`. No migration state is exercised (no pre-existing guide). Budget state: `valid` requires ≤ 32768 bytes; < 1024 bytes headroom emits a non-failing note.

## 2. Standard Pin (`.agents/standard.json`)

| Field | Type | Validation |
|---|---|---|
| `schema_version` | int = 1 | kit `check` against `specs/003-standard-distribution-kit/contracts/standard-state.schema.json` rules |
| `mode` | `vendored-managed-block` | kit `check` |
| `kit_version` | `1.2.0` | must match block ref |
| `standard_version` | `1.2.0` | must match `Version` row and tag |
| `ref` | `v1.2.0` | marker ref equality |
| `commit` | `1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a` | recorded at init from bundle source |
| `standard_sha256` | 64-hex | recomputed over managed payload; mismatch ⇒ `AGENTS.md:block-hash-mismatch` |

**State transitions**: `valid` ⇄ (upgrade path only, out of scope) ; tamper ⇒ invalid (check fails, `upgrade --accept-tamper` refused).

## 3. Installed Kit (`.agents/kit/**`) and Prompts (`.kilo/commands/agents.*.md`)

| Artifact | Source | Validation |
|---|---|---|
| `manifest.json`, `agent-setup.sh`, `agent-setup.py`, `templates/*` | release bundle, byte-identical | manifest hash check (`kit-manifest-corrupt`/`divergent`) |
| `scripts/agent-git-setup.sh`, `gh_token.py`, `.env.example` snapshots | release bundle | offline snapshot equality |
| `.kilo/commands/agents.{init,addendum,verify}.md` | kit prompts | presence (`prompt-file-missing`) |
| `scripts/agent-git-setup.sh`, `scripts/gh_token.py` (root) | kit `exact` install targets | divergence fails init/check (`install-file-diverged`) |
| `.env.example` (root) | kit `augment` target | identity block markers valid; bytes outside block free (`marker-invalid` on malformed markers) |

## 4. Standards Addendum (`agents-addendum.md`)

| Field | Validation |
|---|---|
| Link back to `AGENTS.md` | ENF-01; markdownlint MD051 fragment targets |
| Pinned version statement (`1.2.0`) | must equal pin record |
| Clause-ID citations for every local rule (`AUTO-01`, `AUTO-06`, `SEC-04`, `SEC-08`, `VCS-22`, `ENF-01` …) | must exist in the pinned standard; no redefinition/contradiction (reviewer + verify audit) |
| Local gate table (local commands = CI commands) | AUTO-06; consistency with contracts/gates.md |

## 5. Project Constitution (`.specify/memory/constitution.md`)

| Field | Validation |
|---|---|
| Title `Data Ingestor Constitution`; principles I–V+ | consistency with pinned standard (ENF-01) — verify audit |
| Governance section deferring to standard, amendment + versioning policy | ENF-14 reconciliation rules |
| Footer `Version: 1.0.0 | Ratified: 2026-12-27 | Last Amended: 2026-12-27` | FR-007 requires version + ratification + last-amended recorded |

**State transitions**: `placeholder (current) → ratified v1.0.0 → amended (future, MAJOR/MINOR/PATCH)`.

## 6. Exception Entry (`.exceptions/EXC-<NNNN>.yaml`)

| Field | Rule |
|---|---|
| `id` | `EXC-<NNNN>` unique |
| `clause_id` | `AREA-NN` from standard or `gate:<name>`; secret clauses/gates not waivable |
| `justification`, `remediation_plan` | meaningful text (schema minimum 20 chars) |
| `requested_by`, `approved_by` | `approved_by` = Platform Engineering maintainers; never self-approved |
| `created`, `expires` | quoted ISO dates; `expires` strictly after `created` |
| `status` | `proposed` / `approved` / `expired` / `revoked` |

**Validation**: `ajv-cli` draft2020 against the vendored schema (when entries exist) + `check-ledger.py` expiry rule.

**State transitions / waiver semantics**: `proposed → approved → (expires) expired`; `approved|proposed → revoked`. Only `approved` with unexpired `expires` waives; expired/revoked never waive and never fail on their own. **Initial state of this repo: zero entries; ledger discoverable** (spec edge case).

## 7. Exception Ledger Schema (two identical copies)

Paths: `.github/schemas/exception-ledger.schema.json` and `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json` — byte-identical (`check-docs.py` `schema-drift`/`schema-missing`); vendored from canonical v1.2.0 linked file; provenance recorded in `.exceptions/README.md`.

## 8. Git Workflow Guide (`workflows/git/workflow.md`)

| Field | Validation |
|---|---|
| First line exactly `# Git Workflow` | `check_workflow` |
| Metadata rows incl. `Status: active`, `Version: 1.2.0` (semver), `Last amended: 2026-12-25` (date), `Normative source` → `AGENTS.md` | `check_workflow` |
| Exact 19-H2 sequence incl. `### Agent Publishing Identity` subsection | `check_workflow` |
| Vendored byte-identical from canonical v1.2.0 | diff against release bundle in review |

## 9. Branch-Protection Record (`.github/branch-protection.md`)

| Field | Content |
|---|---|
| Verification status | Host GitHub; rulesets primary + classic fallback; `Last verified` = repository-file review date only |
| Required checks | The ten names from contracts/gates.md; trigger/merge-group consistency statement |
| Default-branch ruleset | Deletion/force-push blocks, linear history, PR + 1 independent approval, stale-approval dismissal, code-owner review, most-recent-push approval, conversation resolution, squash-only, auto head-branch delete, strict status checks, signature not enforced |
| Merge queue decision | Strict up-to-date fallback until queue enabled on a plan that supports it with `merge_group` triggers present |
| Tags/releases decision | No release process (recorded decision); recipe table if introduced |
| Metadata & signing | Branch-name / conventional-commit metadata rules in evaluate mode where supported; signing not provisioned |
| Automation controls | read-only tokens, SHA pins, digest pins, no privileged PR triggers |
| Bypass & break-glass | No standing bypass; named maintainers group only under approved expiring exception |
| Rollout limitations | Public repo: controls available but unapplied; probe facts recorded as remediation inputs |
| Verification matrix | Forbidden-action → expected-result table (direct push, force push, delete, no approval, self-approval, stale approval, unresolved thread, failing/skipped check, non-squash merge, policy change w/o owner review, tag manipulation, non-trunk release) |

**State transitions**: `recorded (files only) → host-applied → live-verified` — the last two require maintainer action and stay **unverified** in this feature.

## 10. Agent Publishing Identity

| Artifact | Validation |
|---|---|
| `scripts/agent-git-setup.sh`, `scripts/gh_token.py` | run only with user-supplied env values; executable bits |
| `.env.example` | kit placeholders (`GH_APP_ID`, `GH_INSTALLATION_ID`, `GH_APP_PEM_PATH`, `GH_APP_SLUG`) only; managed block markers |
| `.env` | absent from repo; untracked (`credentials-tracked` fails kit check; missing = non-failing `.env:credentials-missing` notice) |
| `.kilo/instructions/agent-git.md` + `.kilo/kilo.jsonc` | instruction wired in config; anchor link resolves to workflow guide |
| `.gitignore` | already ignores `.env` — verified, no change |

## 11. Gate

| Attribute | Value |
|---|---|
| Capabilities | standards kit, markdown lint, offline links, structure/clauses/schema-copies, exception ledger, format, lint, types, SCA, SAST, tests, secrets |
| Local surface | contracts/gates.md command table (npm + uv + python3); lychee optional locally, CI-enforced |
| Automation surface | three workflows; ten required check names; security recurrence weekly |
| Finding format | `<file>:<rule>:<fix>`-style actionable output (AUTO-04) |
| Failure semantics | failing/skipped/cancelled/missing ⇒ merge blocked (AUTO-05/08); no `continue-on-error`; no silent suppression |

**State transitions**: `pass ⇄ fail`; a failing gate is fixed or covered by an approved unexpired exception entry (entity 6); secrets can never be waived.

## 12. Mock Data Source (external, documented only)

| Attribute | Value |
|---|---|
| Product | `datasardines/data-producer` (external sibling; not vendored or started) |
| Behavior | deterministic, clock-advancing simulation of one residential Solis S6 5 kW inverter plant |
| Surface | SolisCloud-compatible HTTP API: `/health` (GET, anonymous) + `POST /v1/api/*` business endpoints |
| Envelope | `{"success": true, "code": "0", "msg": "success", "data": …}`; business failures HTTP 200 `success:false`; stable synthetic failure codes |
| Pagination | cursor-based (`minId`, `pageSize` default 20 max 100) |
| Auth layers | function key (host) + optional SolisCloud HMAC headers |
| Contract of record | data-producer `README.md` contract summary; `specs/002-solis-inverter-producer/contracts/contract-notes.md`; OpenAPI + auth-signing fixture (blob-URL references per research D10) |

**Validation**: boundary documented in README + contracts/mock-source-boundary.md without duplication (FR-013); no availability dependency for setup verification (edge case).

## Relationships

```text
AGENTS.md ──pins──> standard.json ──hashes──> managed block
    │                     │
    │ ENF-01              │ installs
    ▼                     ▼
agents-addendum.md   .agents/kit/** + .kilo/commands/agents.*.md
    │                     │
    │ cites               │ installs exact/augment
    ▼                     ▼
constitution.md ──defers──> standard      scripts/agent-git-setup.sh, gh_token.py, .env.example
exception entries ──validated by──> schema copies + check-ledger
branch-protection.md ──names──> gates ──emitted by──> workflows
README.md ──documents──> purpose + mock-source boundary (external: data-producer)
```
