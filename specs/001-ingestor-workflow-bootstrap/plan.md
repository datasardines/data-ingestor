# Implementation Plan: Ingestor Workflow Bootstrap and Product Starting Point

**Branch**: `chore/ingestor-workflow-bootstrap` | **Date**: 2026-12-27 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-ingestor-workflow-bootstrap/spec.md`

## Summary

Bootstrap the `data-ingestor` repository as a governed Data Sardines product repository: pin the canonical Agent Operating Guidelines `v1.2.0` by initializing the canonical standards kit from a deterministic release bundle built at `origin/main` commit `1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a` of `datasardines/agents` (no published `v1.2.0` release exists yet), complete the root agent guide's local region with evidence-backed content, install a real passing quality/security/docs gate toolchain mirrored from the sibling products (`../data-producer` for the Python scaffold and `quality.yml`, `../infrastructure` for the docs toolchain, `docs-quality.yml`, and `security.yml`), and vendor the governance artifacts (addendum, ratified constitution, exception ledger + schema, git workflow guide, branch-protection record, agent publishing identity). The repository documents its purpose — the Data Sardines ingestor, the first product marking the start of Data Sardines work, consuming from multiple sources beginning with the mock datasource produced by `data-producer` — without implementing any ingestion behavior. Host protections are recorded but not applied; live enablement stays unverified pending maintainer action.

## Technical Context

**Language/Version**: Python 3.14 (managed with `uv`, `uv_build` backend) for the product scaffold and gate tools; Python 3.12+ for the vendored docs/ledger check scripts; Node.js 20 for the npm docs toolchain (`markdownlint-cli2`, `ajv-cli`).

**Primary Dependencies**: dev-only Python toolchain pinned in `pyproject.toml` (`ruff`, `ty`, `pip-audit`, `bandit`, `pytest`, `pyyaml==6.0.4`, `jsonschema`) locked in `uv.lock`; npm devDependencies pinned in `package.json`/`package-lock.json` (`ajv-cli 5.0.0`, `ajv-formats 3.0.1`, `markdownlint-cli2 0.24.2`); `pyyaml==6.0.4` + `semgrep==1.189.0` pinned in `requirements-ci.txt`. No runtime dependencies — the package has no ingestion behavior in this feature.

**Storage**: N/A. No storage of any kind is introduced (FR-014).

**Testing**: `pytest` (`tests/unit/test_package.py` package smoke test; ledger-expiry behavior is covered by `check-ledger.py` semantics and quickstart failure-mode probes, not by a test file).

**Target Platform**: GitHub Actions `ubuntu-latest` runners plus local Linux/macOS development shells; the governance checks must pass offline from committed files alone.

**Project Type**: Governance bootstrap of an empty product repository + minimal importable Python package (`src/data_ingestor/`) so the quality gates are real and passing.

**Performance Goals**: N/A for product behavior (no behavior in this feature). Docs/structure checks complete in seconds; CI feedback within the standard's AUTO-07 expectation.

**Constraints**: Offline-capable compliance verification (FR-003); standard context budget of 32768 bytes for root `AGENTS.md` with ≥1024 bytes headroom; no commits/pushes/PRs during implementation (CTO approval gate); no live host-protection changes; all workflow actions pinned by full-length commit SHA; `permissions: contents: read`; no `continue-on-error`; existing files (`README.md`, `.gitignore`, `.kilo/commands/speckit.*.md`, `.specify/**`, `specs/**`) preserved.

**Scale/Scope**: ~40 projected repository files across 6 implementation phases (see Project Structure). One feature directory: `specs/001-ingestor-workflow-bootstrap/`.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The current `.specify/memory/constitution.md` is the unratified spec-kit placeholder template (`[PRINCIPLE_1_NAME]` etc.). FR-007 and Clarifications require this feature to replace it with a ratified product constitution consistent with the pinned standard. Until that artifact lands, this check is evaluated against the pinned Data Sardines Agent Operating Guidelines `v1.2.0` clauses in the canonical `AGENTS.md` (the constitution must be consistent with them, per ENF-01):

| Gate / clause | Status | Notes |
|---|---|---|
| Standard carried in managed block, valid pin, kit + prompts installed (FR-001, ENF-01) | SATISFIED BY DESIGN | Phase A initializes from the pinned `v1.2.0` bundle; `check` verifies offline. |
| Evidence-backed local region, zero placeholders (FR-002, ENF-01, DOCS-01) | SATISFIED BY DESIGN | `/agents.init` rules applied manually with repository evidence; verified in quickstart. |
| Single local command set reproducing merge-blocking gates (FR-004, AUTO-06) | SATISFIED BY DESIGN | Contracts in [contracts/gates.md](contracts/gates.md); validated in quickstart. |
| Merge-blocking automation + recurring security schedule (FR-005, AUTO-01/02, SEC-04) | SATISFIED BY DESIGN | Three workflows mirrored from siblings with pinned SHAs; schedule included. |
| No contradiction between local guidance and standard clauses (ENF-01) | SATISFIED BY DESIGN | Addendum cites clause IDs, narrows only; constitution defers to the standard (ENF-14). |
| No ingestion behavior/storage/production sources (FR-014, YAGNI MAINT-02) | SATISFIED BY DESIGN | Scaffold is a package marker + smoke test only. |
| Synthetic placeholders only (FR-015, SEC-08) | SATISFIED BY DESIGN | `.env.example` carries kit placeholders; no real credentials. |
| Deviations via approved expiring ledger entries; no self-approval (FR-008, ENF-04/05/06) | SATISFIED BY DESIGN | Ledger + schema + `check:ledger` installed empty; no entries proposed as approved. |
| Host-only settings recorded, marked unverified (FR-009, VCS-18/22) | SATISFIED BY DESIGN | Branch-protection record carries probe evidence + verification matrix. |

**No violations. No Complexity Tracking entries required.** Post-design re-check: all planned artifacts map 1:1 to spec FRs; no gate is weakened or skipped; the placeholder constitution replacement is itself a gated deliverable (FR-007), so the final state has a ratified constitution consistent with the pinned standard.

## Project Structure

### Documentation (this feature)

```text
specs/001-ingestor-workflow-bootstrap/
├── plan.md                        # This file (/speckit.plan command output)
├── research.md                    # Phase 0 output (/speckit.plan command)
├── data-model.md                  # Phase 1 output (/speckit.plan command)
├── quickstart.md                  # Phase 1 output (/speckit.plan command)
├── checklists/requirements.md     # Existing spec-quality checklist (unchanged)
├── contracts/                     # Phase 1 output (/speckit.plan command)
│   ├── bootstrap-procedure.md     # Repeatable governed-bootstrap procedure for this repo
│   ├── gates.md                   # Required workflows, exact check names, local command set
│   └── mock-source-boundary.md    # First data source documentation contract (FR-013)
└── tasks.md                       # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
# Phase A — standard pin & kit (US1)
AGENTS.md                          # managed v1.2.0 block + evidence-backed local region (kit-rendered, then completed)
.agents/standard.json              # pin record (version 1.2.0, ref v1.2.0, commit 1115e1b…, standard_sha256)
.agents/kit/manifest.json          # kit manifest snapshot
.agents/kit/agent-setup.sh         # kit entrypoint snapshot
.agents/kit/agent-setup.py         # kit implementation snapshot
.agents/kit/templates/             # root-agents.md.tmpl, addendum.md.tmpl
.agents/kit/scripts/               # agent-git-setup.sh, gh_token.py offline snapshots
.agents/kit/.env.example           # offline snapshot for check
.kilo/commands/agents.init.md      # installed reusable prompt
.kilo/commands/agents.addendum.md  # installed reusable prompt
.kilo/commands/agents.verify.md    # installed reusable prompt
scripts/agent-git-setup.sh         # publishing identity setup (kit install target, executable)
scripts/gh_token.py                # GitHub App token helper (kit install target, executable)
.env.example                       # placeholder identity variables (kit augment target; no real values)

# Phase B — Python scaffold (US2)
pyproject.toml                     # project + dev group + ruff/ty/pytest/bandit config
.python-version                    # 3.14
src/data_ingestor/__init__.py      # importable package marker (no behavior)
tests/unit/test_package.py         # package smoke test
uv.lock                            # locked environment (generated by uv sync)

# Phase C — docs/governance toolchain (US2)
package.json                       # npm scripts: lint:docs, check:docs, check:ledger, check:standards
package-lock.json                  # pinned lockfile (generated by npm install)
.markdownlint.json                 # markdownlint-cli2 config (mirrors ../infrastructure)
requirements-ci.txt                # pyyaml==6.0.4, semgrep==1.189.0
.github/scripts/check-docs.py      # structure/clause/schema-copy check
.github/scripts/check-ledger.py    # ledger expiry check
.github/scripts/check-ledger.sh    # ajv schema validation + expiry check wrapper

# Phase D — governance artifacts (US1, US3, US4)
agents-addendum.md                 # ENF-01 addendum citing pinned version + clause IDs
.specify/memory/constitution.md    # REPLACES placeholder: ratified product constitution
.exceptions/README.md              # ledger convention, fields, validation, schema provenance
.github/schemas/exception-ledger.schema.json                          # vendored schema copy
specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json  # identical schema copy
workflows/git/workflow.md          # canonical v1.2.0 git workflow guide (vendored)
.github/CODEOWNERS                 # independent review for policy/automation/standard paths
.github/branch-protection.md       # required checks, ruleset target, verification matrix, live-probe record
.kilo/instructions/agent-git.md    # agent publishing identity instruction
.kilo/kilo.jsonc                   # Kilo config wiring agent-git instruction
README.md                          # REWRITTEN: product purpose, first source boundary, gate command set

# Phase E — automation (US2)
.github/workflows/docs-quality.yml # markdown-lint, link-check, structure-and-clause-check, exception-ledger, standards-check
.github/workflows/quality.yml      # gates (format/lint/types/sca/sast/tests), secrets (gitleaks)
.github/workflows/security.yml     # secret-scan, component-analysis, static-security; weekly schedule

# Unchanged (preserved per FR-014)
.gitignore                         # already ignores .env (Environments section) — verified, no change needed
.kilo/commands/speckit.*.md        # spec-kit commands
.specify/**                        # templates/scripts; memory/constitution.md replaced per FR-007
specs/001-ingestor-workflow-bootstrap/**  # this feature
```

**Structure Decision**: Single-project Python layout (`src/data_ingestor/`, `tests/unit/`) mirroring `../data-producer`, plus the infrastructure-style docs/governance surface at the repository root and under `.github/`. The implementation is split into six phase groups (A–F above), each small enough for one parallel subagent (≤6 tasks); dependencies are A → D → E/F for the governance chain and B, C independent of A, with E depending on C and F running last across everything.

## Implementation Phase Mapping (input to /speckit.tasks)

| Phase | User story | Group contents (≤6 tasks each) | Depends on |
|---|---|---|---|
| A. Pin & kit init | US1 | Build deterministic v1.2.0 release bundle in /tmp from clean copy at commit `1115e1b3…`; run kit `init --repo . --name data-ingestor`; verify pin/kit/prompt files; complete local region with evidence; run `agent-setup.sh check`; addendum draft | — |
| B. Python scaffold | US2 | `pyproject.toml` + `.python-version`; `src/data_ingestor/__init__.py`; `tests/unit/test_package.py`; `uv sync` to produce `uv.lock`; run ruff/ty/pytest | — |
| C. Docs toolchain | US2 | `package.json` scripts + `.markdownlint.json` + `requirements-ci.txt`; vendor `.github/scripts/check-docs.py`, `check-ledger.py`, `check-ledger.sh` (ruff-clean adaptations); `npm install` to produce lockfile | A (check-docs needs AGENTS.md), D (check-docs needs workflow.md + schema copies + README) |
| D. Governance artifacts | US1, US3, US4 | Vendored `workflows/git/workflow.md` + schema copies; `.exceptions/README.md`; ratified constitution (replace placeholder); `agents-addendum.md` finalize; `README.md` rewrite; `CODEOWNERS`; `branch-protection.md` (+ read-only live probe); `.kilo/instructions/agent-git.md` + `.kilo/kilo.jsonc` | A |
| E. Workflows | US2 | `docs-quality.yml`; `quality.yml`; `security.yml` with pinned SHAs, read-only permissions, no `continue-on-error` | B, C, D (file lists + commands must exist) |
| F. Verification | All | Run every local gate from a clean state; idempotency replay of kit init; tamper/failure-mode probes; placeholder scan; trigger-vs-record consistency check; report verified/breached/unverifiable items | A–E |

## Complexity Tracking

> Not required — no constitution-check violations to justify.
