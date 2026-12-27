# Phase 0 Research: Ingestor Workflow Bootstrap

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Date**: 2026-12-27

Every decision below was verified against the canonical and sibling repositories on 2026-12-27. Format: Decision / Rationale / Alternatives considered.

## D1. Standard pin source and version

- **Decision**: Pin Data Sardines Agent Operating Guidelines **`v1.2.0`**, initialized from a deterministic release bundle built in `/tmp` from a clean copy of `../agents` at `origin/main` commit `1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a`, tagged `v1.2.0` in the temporary copy so `release-bundle` accepts it.
- **Verified during planning** (must be re-verified at implementation start):
  - `git -C ../agents rev-parse origin/main` → `1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a` (after `git fetch origin`; local `main` is behind at `e3d11c7` — use `origin/main`, not local `main`).
  - `git -C ../agents show origin/main:AGENTS.md` → metadata row `| Version | 1.2.0 |`, `Last amended 2026-12-25`, includes the agent publishing identity feature (PR #10).
  - `git -C ../agents tag -l` → only `v1.1.0`; **no `v1.2.0` tag or release exists upstream**, which is why the bundle is built locally per the resolved PO decision.
  - The commit is 64-hex (SHA-256 object format); `release-bundle` accepts 40- or 64-hex commits and requires a clean tree plus a tag matching the `Version` row (`AGENTS.md:version-tag-mismatch` otherwise).
- **Rationale**: The spec clarifications resolve the pin to the current canonical main line rather than the older `v1.1.0` used by siblings. `kit/README.md` documents exactly this path for "verifying a release before its assets are published": a clean checkout at the release tag. Building via `release-bundle` additionally exercises the canonical deterministic archive path and produces `manifest.json` with per-file SHA-256 values and `bundle_sha256` for provenance.
- **Alternatives considered**:
  - *Init from a plain tagged checkout* (`git clone --branch v1.2.0 …` per kit README) — rejected: no upstream tag exists; tagging a local copy gives the same determinism plus a verifiable bundle.
  - *Wait for the published v1.2.0 release* — rejected: blocks the bootstrap on an external action with no date.
  - *Pin `v1.1.0` like `../data-producer`* — rejected by clarification; it would miss the publishing-identity tooling the spec explicitly requires (FR-010).

## D2. Kit initialization path and product name

- **Decision**: Extract the built `datasardines-agents-kit-v1.2.0.tar.gz` into a temp dir and run `python3 <tmp>/kit/agent-setup.py init --repo <repo root> --name data-ingestor`. Commit is recorded in `.agents/standard.json` automatically (`build_pin` reads source commit/ref). Expected pin shape (mirroring `../data-producer/.agents/standard.json`): `{"schema_version": 1, "mode": "vendored-managed-block", "kit_version": "1.2.0", "standard_version": "1.2.0", "ref": "v1.2.0", "commit": "1115e1b3…", "standard_sha256": "<sha256 of rendered block>"}`.
- **Verified during planning**:
  - `cmd_init` discovers the canonical root relative to the script location (`resolve_init_source()`), renders the standard into `<!-- BEGIN datasardines:standard v1.2.0 --> … <!-- END datasardines:standard -->`, demotes the canonical H1 to `## Agent Operating Guidelines`, and rewrites links to the three `linked_files` as canonical GitHub blob URLs (`https://github.com/datasardines/agents/blob/v1.2.0/<path>`).
  - Init writes only: root `AGENTS.md`, `.agents/standard.json`, `.agents/kit/**` (manifest, entrypoint, implementation, templates, script snapshots, `.env.example` snapshot), `.kilo/commands/agents.{init,addendum,verify}.md`, executable `scripts/agent-git-setup.sh` + `scripts/gh_token.py`, and root `.env.example` (`augment` target; missing file → written from kit source). It never creates `.env` and never writes a secret.
  - This repository has **no existing root `AGENTS.md`**, so the unmarked-file migration path (`existing-file-unmarked`) does not trigger; the spec's migration edge case is not exercised.
  - Idempotency: rerunning init with unchanged inputs is byte-identical; local content outside markers is untouched.
- **Rationale**: The bundle path is the kit's documented consumer flow and keeps every installed byte traceable to the pinned release artifacts.
- **Alternatives considered**: *Run `bootstrap.sh`* — rejected: it downloads GitHub release assets and no public release exists. *Init directly from the tagged temp checkout* — viable equivalent, but the bundle path also validates the release archive and manifest, which strengthens provenance (and matches the resolved PO decision wording).

## D3. Product scaffold and Python toolchain

- **Decision**: Mirror `../data-producer/pyproject.toml` conventions: project `data-ingestor`, `version = "0.1.0"`, `requires-python = ">=3.14,<3.15"`, **no runtime dependencies**, dev group `pre-commit`-free with `ruff`, `ty`, `pip-audit`, `bandit`, `pytest`, `pyyaml==6.0.4`, `jsonschema`; build backend `uv_build>=0.13.7,<0.14.0`; ruff `target-version = "py314"`, `line-length = 88`, `extend-exclude = [".specify", ".agents"]`, lint select `["E", "F", "I", "UP", "B"]`; `ty` python-version 3.14; pytest `testpaths = ["tests"]` with the `slow` marker convention; bandit `exclude_dirs = ["tests", ".venv"]`. Files: `.python-version` (`3.14`), `src/data_ingestor/__init__.py`, `tests/unit/test_package.py`, `uv.lock` (generated by `uv sync`).
- **Rationale**: Resolved clarification — Python 3.14 + uv minimal package matching the sibling Python product so the quality gates are real and passing. No `pre-commit` (the resolved PO decision's dependency list omits it; hooks are optional under the standard and the local command set is the documented source of truth). `pyyaml`/`jsonschema` in the dev group give the ledger checks and any future schema validation a locked, auditable home.
- **Alternatives considered**: *Empty repo with no code* — rejected: gates would have nothing real to check (AUTO gates must run and pass on product code). *Copy `pre-commit` too* — rejected: adds surface the resolved decision excludes; pre-commit is optional per sibling precedent and the addendum documents gates directly.
- **Note**: ruff runs repo-wide (`uv run ruff format --check .`, `ruff check .`), so the vendored `.github/scripts/*.py` files must be ruff-format- and lint-clean. D5 covers the adaptation rule.

## D4. Docs/governance local toolchain

- **Decision**: Mirror `../infrastructure`: `package.json` (private, devDeps `ajv-cli 5.0.0`, `ajv-formats 3.0.1`, `markdownlint-cli2 0.24.2`; scripts `lint:docs`, `check:docs`, `check:ledger`, `check:standards`) over the seven-file Markdown set (`AGENTS.md`, `README.md`, `agents-addendum.md`, `.github/branch-protection.md`, `workflows/git/workflow.md`, `.exceptions/README.md`, `.kilo/instructions/agent-git.md`); `.markdownlint.json` copied verbatim; `requirements-ci.txt` copied verbatim (`pyyaml==6.0.4`, `semgrep==1.189.0`); `.github/scripts/check-docs.py`, `check-ledger.py`, `check-ledger.sh` vendored from `../infrastructure`.
- **Verified during planning** (constraints the vendored scripts impose on this repo):
  - `check-docs.py AGENTS.md workflows/git/workflow.md` requires: exactly one H1 in `AGENTS.md`; the only H2 is `Agent Operating Guidelines` (i.e., **no local H2 headings in the local region**); the exact 11-section H3 sequence of standard v1.2.0; unique clause IDs across all 7 areas; byte-identical schema copies at `.github/schemas/exception-ledger.schema.json` and `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json` (`SCHEMA_COPIES` already match the resolved PO paths — no path adaptation needed).
  - `check_workflow` requires `workflows/git/workflow.md` to start with exactly `# Git Workflow`, carry the metadata rows including `Normative source`, and have the exact 19-H2 sequence; the canonical v1.2.0 guide satisfies both (H2 list verified at the pinned commit).
  - `check-ledger.sh` runs `npx --no-install ajv-cli` over `.exceptions/*.yaml|yml` when entries exist, then `check-ledger.py` (blocks approved entries past `expires`; revoked entries never waive).
  - `package-lock.json` must be committed and `npm ci` must work from it (CI runs `npm ci` in three jobs).
- **Rationale**: Resolved clarification — npm scripts mirroring `../infrastructure` plus Python for the structure/ledger scripts, with a pinned lockfile; gives identical local/CI behavior and identical rule ids across products.
- **Alternatives considered**: *data-producer style* (pytest-based ledger test, no npm) — rejected by clarification; producer's approach predates the infrastructure alignment and lacks markdownlint/ajv gates.

## D5. Vendored check-script adaptation rule

- **Decision**: Vendor `check-docs.py`, `check-ledger.py`, `check-ledger.sh` with behavior identical to `../infrastructure`, applying only mechanical adjustments so the repo-wide ruff gates pass (import order, line length ≤ 88, formatting). No rule, message, exit-code, or path changes.
- **Rationale**: `uv run ruff check .` covers `.github/scripts/` (not excluded), and AUTO-05 forbids weakening or locally disabling required checks — the only compliant way to keep both gates green is formatting-level normalization.
- **Alternatives considered**: *Exclude `.github` from ruff* — rejected: contradicts the mirrored producer config (excludes only `.specify`/`.agents`) and would silently narrow the lint gate. *Reimplement the scripts* — rejected: drift risk against the canonical checks.

## D6. Workflows and action pinning

- **Decision**: Three workflows, mirrored from siblings with **identical job names** (check names must match the branch-protection record exactly):
  - `.github/workflows/docs-quality.yml` from `../infrastructure` — jobs `markdown-lint`, `link-check` (pinned `lychee-action`, `--no-progress --offline <7 files>`), `structure-and-clause-check` (`python3 .github/scripts/check-docs.py AGENTS.md workflows/git/workflow.md`), `exception-ledger` (`npm ci`; `pip install pyyaml==6.0.4`; `check-ledger.sh`), `standards-check` (`./.agents/kit/agent-setup.sh check`); triggers `pull_request`, `push: main`, `merge_group`.
  - `.github/workflows/quality.yml` from `../data-producer` — jobs `gates` (uv 0.13.7; `uv sync --locked`; `ruff format --check .`; `ruff check .`; `ty check src tests`; `uv export …` + `pip-audit -r`; `bandit -c pyproject.toml -r src -ll`; `pytest`) and `secrets` (gitleaks 8.30.1 binary with pinned SHA-256 `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`, full history); triggers `push: main`, `pull_request: main`, `merge_group`, weekly `schedule 0 3 * * 1`.
  - `.github/workflows/security.yml` from `../infrastructure` — jobs `secret-scan` (gitleaks container by digest `sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f`), `component-analysis` (`aquasecurity/trivy-action`, fs scan, HIGH,CRITICAL, exit 1), `static-security` (`requirements-ci.txt` semgrep `p/ci`, SARIF artifact); triggers `pull_request`, `push: main`, `merge_group`, weekly `schedule 0 3 * * 1`.
  - All workflows: `permissions: contents: read` at workflow level, per-job minimums only, every third-party action pinned to the full-length SHAs already used by the siblings (`actions/checkout@3d3c42e…`, `actions/setup-node@8fccf151…`, `actions/setup-python@6d4fd22b…`, `astral-sh/setup-uv@2a39bcff…`, `lycheeverse/lychee-action@e7477775…`, `aquasecurity/trivy-action@ed142fd0…`, `actions/upload-artifact@cf430e03…`), no `continue-on-error`.
- **Rationale**: Resolved PO decision names exactly these three workflows, their jobs, and the security triggers; sibling mirroring keeps check names and tooling consistent org-wide. The two gitleaks scans (`quality.yml: secrets`, `security.yml: secret-scan`) are deliberate: the former preserves the pre-merge gate set identity with `../data-producer`, the latter is the org-pattern recurring security workflow from `../infrastructure`.
- **Alternatives considered**: *Single combined workflow* — rejected: diverges from siblings and complicates the required-check names recorded per workflow. *Version-tag action refs (`@v7`)* — rejected: SEC/VCS-20 require full-length SHA pinning.

## D7. Governance vendoring set

- **Decision**:
  - `workflows/git/workflow.md`: byte-identical copy of the canonical file at `v1.2.0` (linked file of the kit; passes `check_workflow` — verified).
  - Schema copies: byte-identical copies of `datasardines/agents` `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json` (present in the release bundle as a linked file) at `.github/schemas/exception-ledger.schema.json` and `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json` in this repo.
  - `.exceptions/README.md`: adapted from `../infrastructure` (which already references `.github/schemas/…`), recording canonical provenance (`datasardines/agents` v1.2.0), field table, approver (Platform Engineering maintainers), finite expiry, secret findings never waivable, validation commands. Starts with zero entries.
  - `.specify/memory/constitution.md`: **replace the placeholder template** with the ratified Data Ingestor Constitution — version `1.0.0`, ratified `2026-12-27`, principles (source-contract-first integration, schema-validated ingestion boundaries, test-first, simplicity/observability, synthetic data only, no-ingestion-in-bootstrap constraint), governance deferring to the pinned standard (ENF-01, ENF-14) with the standard prevailing on conflict.
  - `agents-addendum.md`: per kit template + `/agents.addendum` rules — link back to `AGENTS.md`, pinned version `1.2.0`, clause-ID citations (AUTO-01/06, SEC-04/08, VCS-22, ENF-01) for local narrowings (gate table, schedule, ledger pointer), escalation rule; no redefinition.
  - `README.md`: rewritten (preserving the H1 `data-ingestor` and the one-line OPC description where accurate) with product purpose (FR-012), first-source boundary summary pointing at the data-producer contract (FR-013, see contracts/mock-source-boundary.md), explicit out-of-scope statement (FR-014), install/verify commands, and the full local gate command table (AUTO-06).
  - `.github/CODEOWNERS`: infrastructure's path set with owner `@bendlikeabamboo` (verified: that account is the repo owner; no org team handle exists — keep the documented caveat comment).
  - `.kilo/instructions/agent-git.md` + `.kilo/kilo.jsonc`: adapted from `../infrastructure` (anchor link target `#agent-publishing-identity` exists in the v1.2.0 workflow guide — verified).
  - `.gitignore`: **no change needed** — verified it already ignores `.env` (Environments section), satisfying FR-010's untracked-credentials requirement.
- **Rationale**: The bootstrap contract steps 5–6 (`../infrastructure/specs/003-agents-bootstrap-alignment/contracts/bootstrap-procedure.md`) define exactly this vendoring set; product-specific pieces (Terraform, deployment workflows, plan-limitation narratives about the private plan) are **not** copied.
- **Alternatives considered**: *Copy data-producer's older `.exceptions/README.md`* — rejected: it references the v1.1.0 schema path and a pytest-based validation that this repo's resolved toolchain doesn't include.

## D8. Branch-protection record and live host posture

- **Decision**: `.github/branch-protection.md` adapted from `../infrastructure`'s record, restyled for a code repository: required-check table listing all **ten** names (`markdown-lint`, `link-check`, `structure-and-clause-check`, `exception-ledger`, `standards-check`, `gates`, `secrets`, `secret-scan`, `component-analysis`, `static-security`) with trigger consistency statement (`pull_request`, `push: main`, `merge_group`; `quality.yml` + `security.yml` weekly schedule); default-branch ruleset table with classic fallback; merge-queue decision (strict up-to-date fallback until the queue is enabled and all workflows report on `merge_group`); tag/release decision (**no release process exists** — recorded decision; tag ruleset recipe if releases are introduced); metadata/signing decisions; automation controls; bypass/break-glass; rollout limitations; forbidden-action verification matrix.
- **Live-host posture** (resolved PO decision): the implementation runs a **read-only probe** and records the result as remediation input, never as verification. Observed at planning time and to be re-confirmed at implementation: `gh api repos/datasardines/data-ingestor/rulesets` → `[]` (no rulesets configured); classic branch protection on `main` → HTTP 404 (none). The repository is public, so rulesets are plan-available — they are simply unapplied. The record marks **host enablement unverified pending maintainer action**; `Last verified` records the repository-file review only. No approvals are fabricated and no exception entries are created for host gaps — they are listed for the CTO/maintainer, matching the infrastructure precedent where proposed-but-unapproved entries waive nothing.
- **Rationale**: FR-009 + clarification: record exact check names, probe read-only, mark unverified, report to CTO. Host settings cannot be proven from repository files (spec Assumptions).
- **Alternatives considered**: *Apply rulesets via `gh api`* — rejected: host changes are maintainer action, out of scope for the implementation, and blocked by the no-commit/push clarification posture.

## D9. Link checking and the lychee gap

- **Decision**: CI enforces the offline link check via pinned `lychee-action` with `--no-progress --offline <7 Markdown files>`. Locally, lychee is **not installed** on this machine; the README/addendum document the link check as CI-enforced with an optional local prerequisite (`lychee` installed), exactly as `../infrastructure/README.md` treats it ("Offline link check (lychee installed) / required locally: No").
- **Offline expectation**: `--offline` validates relative links and fragments inside the repository and **skips remote URLs** — this matters because the managed standard block intentionally contains canonical blob URLs (`https://github.com/datasardines/agents/blob/v1.2.0/…`) and cross-repo references to data-producer use blob URLs rather than sibling-relative paths (which would not exist in a fresh clone).
- **Rationale**: The check must pass in a fresh clone with no sibling repos (FR-003); documenting the gap honestly beats fabricating a local pass.
- **Alternatives considered**: *Install lychee as a prerequisite everywhere* — rejected: not available locally, and the standard only requires a documented way to reproduce gates where tooling exists; CI remains the merge-blocking enforcement point.

## D10. Cross-repo references to the mock datasource

- **Decision**: Reference the data-producer contract by canonical GitHub blob URLs and by repo-relative citation text, never by `../data-producer/…` relative links. Recorded reference targets (paths verified in `../data-producer` today): `README.md` (contract summary), `specs/002-solis-inverter-producer/contracts/contract-notes.md` (authoritative detail), `specs/002-solis-inverter-producer/contracts/soliscloud-api.openapi.yaml`, `contracts/fixtures/auth-signing-vector.json`. Informational snapshot: data-producer `main` at `7182452c32f1bb278b3e4a51d63473143a837bacce8804acf70680a51b40353c` (no tags published); the ingestor pins an exact producer ref only when real integration work starts (out of scope here).
- **Rationale**: FR-013 requires pointing at, not duplicating, the producer contract; fresh-clone offline checks (edge case: datasource unavailable) must not depend on sibling checkouts.
- **Alternatives considered**: *Vendor the OpenAPI document* — rejected: duplication contradicts FR-013 and the boundary contract; *relative sibling links* — rejected: broken in fresh clones/CI.

## D11. Local region content and context budget

- **Decision**: The kit-rendered local scaffold region is completed per `/agents.init` rules with only evidence-backed values: product summary (ingestor; first Data Sardines product; consumes from multiple sources, first = mock datasource from data-producer), stack line (Python 3.14/uv; `src/data_ingestor/`; scaffold-only), gate pointers (addendum table + `npm run` commands + `agent-setup.sh check`), pointer lines to `README.md` and `agents-addendum.md`. Unestablished facts (none expected) would stay `[NEEDS CLARIFICATION: …]` and be reported. Formatting constraint: local content uses plain lines/lists only — **no additional H2/H3 headings** (check-docs enforces the exact heading set). Budget: composed `AGENTS.md` must stay ≤ 32768 bytes with ≥ 1024 bytes headroom (kit template reserves this; verified against producer's composed guide).
- **Rationale**: FR-002/SC-002 (zero placeholders, 100% evidence traceability) and the kit's context-budget rules.
- **Alternatives considered**: *Rich local section headings* — rejected by the structure check; detail belongs in the addendum (spec edge case).

## D12. No-commit posture

- **Decision**: Implementation stays in the working tree on `chore/ingestor-workflow-bootstrap` (name verified against VCS-03 pattern `type/short-description`). No `git add`/`commit`/`push`/PR. Verification evidence is produced by running gates; the human/CTO decides when to commit and publish (then via the publishing-identity flow).
- **Rationale**: Resolved clarification — changes are committed/pushed/PR'd only after CTO approval.
- **Alternatives considered**: *Commit per phase* — rejected by clarification; *separate worktree* — unnecessary, branch already checked out.
