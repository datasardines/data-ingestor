# Contract: Required Gates, Automation, Check Names, and Local Command Set

**Feature**: [../spec.md](../spec.md) | **Plan**: [../plan.md](../plan.md) | **Date**: 2026-12-27

This contract defines the workflow interfaces, exact required check names, triggers, and the single documented local command set that reproduces every merge-blocking check (FR-004, FR-005, AUTO-01/02/05/06). It is adapted from `../infrastructure/specs/003-agents-bootstrap-alignment/contracts/gate-contract.md` with the language-appropriate quality gates of `../data-producer`.

## Required Workflows and Check Names

All three workflows use workflow-level `permissions: contents: read` with minimal per-job elevation, pin third-party actions to full-length commit SHAs (container images by immutable digest, binaries by verified SHA-256), and never use `continue-on-error` on required steps.

| Workflow file | Job / required check name | Trigger events | Purpose | Key commands/tools |
|---|---|---|---|---|
| `.github/workflows/docs-quality.yml` | `markdown-lint` | `pull_request`, `push` to `main`, `merge_group` | Documentation lint | `npm ci`; `npm run lint:docs` (`markdownlint-cli2`) |
| `.github/workflows/docs-quality.yml` | `link-check` | `pull_request`, `push` to `main`, `merge_group` | Offline link verification | pinned `lychee-action`, `--no-progress --offline` over the Markdown file set |
| `.github/workflows/docs-quality.yml` | `structure-and-clause-check` | `pull_request`, `push` to `main`, `merge_group` | Root guide + workflow guide structure, clause IDs, schema-copy integrity | Python 3.12; `python3 .github/scripts/check-docs.py AGENTS.md workflows/git/workflow.md` |
| `.github/workflows/docs-quality.yml` | `exception-ledger` | `pull_request`, `push` to `main`, `merge_group` | Schema-validate entries; block expired approved exceptions | `npm ci`; `pip install pyyaml==6.0.4`; `bash .github/scripts/check-ledger.sh` |
| `.github/workflows/docs-quality.yml` | `standards-check` | `pull_request`, `push` to `main`, `merge_group` | Installed standards kit integrity | `./.agents/kit/agent-setup.sh check` |
| `.github/workflows/quality.yml` | `gates` | `pull_request` (main), `push` to `main`, `merge_group`, weekly schedule | Format, lint, types, SCA, SAST, tests | uv 0.13.7; `uv sync --locked`; `uv run ruff format --check .`; `uv run ruff check .`; `uv run ty check src tests`; `uv export --format requirements-txt --no-emit-project --output-file "$RUNNER_TEMP/requirements.txt" && uv run pip-audit -r "$RUNNER_TEMP/requirements.txt"`; `uv run bandit -c pyproject.toml -r src -ll`; `uv run pytest` |
| `.github/workflows/quality.yml` | `secrets` | `pull_request` (main), `push` to `main`, `merge_group`, weekly schedule | Secret detection across history | gitleaks 8.30.1 binary, SHA-256 verified before use; `detect --source . --redact --verbose` |
| `.github/workflows/security.yml` | `secret-scan` | `pull_request`, `push` to `main`, `merge_group`, weekly schedule | Secret detection (org-pattern security workflow) | gitleaks container by digest; `detect --source=/repo --verbose --redact --exit-code 1`, full checkout depth |
| `.github/workflows/security.yml` | `component-analysis` | `pull_request`, `push` to `main`, `merge_group`, weekly schedule | Vulnerable component scan | `aquasecurity/trivy-action`, fs scan, severity HIGH,CRITICAL, exit code 1 |
| `.github/workflows/security.yml` | `static-security` | `pull_request`, `push` to `main`, `merge_group`, weekly schedule | Static insecure-pattern analysis | `pip install -r requirements-ci.txt` (pinned semgrep 1.189.0); `semgrep scan --config=p/ci --metrics=off --error --sarif --output=semgrep.sarif`; SARIF artifact upload |

**Rules**:
- Check names are the exact job names above; renaming a job requires updating `.github/branch-protection.md` in the same change.
- A skipped, cancelled, missing, or unavailable required check blocks merge (AUTO-05, AUTO-08, VCS-07, VCS-22).
- No workflow checks out untrusted pull-request code in a privileged trigger with secrets or write tokens; no `pull_request_target`.
- The duplicated gitleaks scan (`quality.yml: secrets` and `security.yml: secret-scan`) is deliberate: the former keeps the pre-merge gate set identical to `../data-producer`, the latter is the recurring org-pattern security workflow from `../infrastructure`. Neither may be removed without updating this contract, the record, and the sibling comparison in the same change.
- Markdown file set for `lint:docs` and `link-check`: `AGENTS.md README.md agents-addendum.md .github/branch-protection.md workflows/git/workflow.md .exceptions/README.md .kilo/instructions/agent-git.md`. Extending the set updates the npm script, the workflow arguments, and this contract together.
- This feature adds no deployment workflow; there is nothing deployment-related to preserve beyond existing repository files (none exist).

## Local Reproducibility Contract

`package.json` scripts and pinned tooling MUST provide the local equivalents below; `README.md` and `agents-addendum.md` document them. All commands run from the repository root.

| Gate | Local command | Prerequisites | CI-enforced |
|---|---|---|---|
| Standards kit | `./.agents/kit/agent-setup.sh check` | Python 3.12+ | `standards-check` |
| Markdown lint | `npm ci && npm run lint:docs` | Node.js 20 | `markdown-lint` |
| Structure/clauses/schema copies | `npm run check:docs` (wraps `python3 .github/scripts/check-docs.py AGENTS.md workflows/git/workflow.md`) | Python 3.12+ | `structure-and-clause-check` |
| Exception ledger | `npm run check:ledger` (schema validation when entries exist + `python3 .github/scripts/check-ledger.py`) | Node.js 20, Python 3.12+ (`pyyaml` available) | `exception-ledger` |
| Offline links | `lychee --offline --no-progress AGENTS.md README.md agents-addendum.md .github/branch-protection.md workflows/git/workflow.md .exceptions/README.md .kilo/instructions/agent-git.md` | lychee installed — **optional locally; not installed on the development machine** | `link-check` |
| format | `uv run ruff format --check .` | uv, Python 3.14 | `gates` |
| lint | `uv run ruff check .` | uv | `gates` |
| types | `uv run ty check src tests` | uv | `gates` |
| sca | `uv export --format requirements-txt --no-emit-project --output-file /tmp/req.txt && uv run pip-audit -r /tmp/req.txt` | uv | `gates` |
| sast | `uv run bandit -c pyproject.toml -r src -ll` | uv | `gates` |
| tests | `uv run pytest` | uv | `gates` |
| secrets | `gitleaks detect --source . --redact --verbose` | gitleaks on PATH or container — optional locally | `secrets`, `secret-scan` |
| Component analysis | pinned Trivy equivalent, HIGH,CRITICAL, exit 1 | Trivy — optional locally | `component-analysis` |
| Static security | `pip install -r requirements-ci.txt && semgrep scan --config=p/ci --metrics=off --error` | Python 3.12+ | `static-security` |

Pinned versions in `package.json`/`package-lock.json` and `requirements-ci.txt` MUST match the workflow installs. Scripts MUST exit non-zero on failure and print actionable findings (`<file>:<rule>:<fix>`-style); they MUST NOT suppress or skip findings. The offline link check expectation: `lychee --offline` validates relative links and in-page fragments and skips remote URLs (including the canonical blob URLs inside the managed standard block and the cross-repo data-producer references), so a fresh clone passes without network access; local lychee absence is documented, and CI remains the merge-blocking enforcement point for `link-check`.

## Exception Ledger Contract

- Directory: `.exceptions/` with `README.md` documenting convention, fields, approver (`Platform Engineering maintainers`), finite expiry, remediation, status values, secret non-waivability, and validation commands.
- Schema: `.github/schemas/exception-ledger.schema.json`, vendored byte-identical from canonical v1.2.0 `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json`, mirrored at that same path in this repository; provenance recorded in `.exceptions/README.md`.
- Entries: one YAML document per file named `EXC-<NNNN>.yaml`; required fields `id`, `clause_id`, `justification`, `requested_by`, `approved_by`, `created`, `expires`, `remediation_plan`, `status`; dates are quoted ISO strings.
- Validation: ajv schema validation (when entries exist) plus `check-ledger.py` expiry rule. Expired `approved` and `revoked` entries waive nothing.
- Initial state: zero entries; ledger and schema remain discoverable.
- No standing bypass and no self-approved exceptions by the implementing agent; anything proposed is left unapproved and waives nothing.

## Branch Protection Policy Record Contract

`.github/branch-protection.md` MUST record (adapted from the infrastructure baseline, Terraform/deployment content dropped):

1. Host, mechanism (rulesets primary, classic fallback), record path, last-verified date with the explicit repository-file vs live-host distinction.
2. The exact required-check table above and the trigger/merge-group consistency statement.
3. Default-branch ruleset/fallback mapping: deletions, force pushes, linear history, PR requirement, ≥1 independent approval, stale-approval dismissal, code-owner review, approval of most recent reviewable push, conversation resolution, squash-only merge, auto head-branch deletion, required status checks strict, signature not enforced, update/create restrictions.
4. Merge queue decision: strict up-to-date fallback until the queue is available and all required workflows trigger on `merge_group`.
5. Tag/release decision: no versioned release process exists (recorded decision); `refs/tags/v*` protection recipe if releases are introduced.
6. Metadata and signing decisions (branch-name/conventional-commit metadata rules evaluate-mode where supported; signing not provisioned; any deviation needs an approved expiring ledger entry).
7. Automation controls: read-only default token, per-job elevation, SHA/digest pinning, no untrusted PR code with secrets/write tokens, code-owner review per `.github/CODEOWNERS`.
8. Bypass/break-glass: no standing bypass; named Platform Engineering maintainers group only under an approved expiring exception with verification and restoration.
9. Rollout and known limitations, including the read-only live-host probe results (rulesets `[]`, classic protection 404 on `main`, public repository — controls available but unapplied) recorded as remediation inputs, never as verification.
10. The forbidden-action verification matrix; `Last verified` updates only after a maintainer executes it live.

## Code Ownership Contract

`.github/CODEOWNERS` assigns independent review to `@bendlikeabamboo` (the actual maintainer; no org team handle exists — caveat recorded in-file) for at least: `.github/workflows/**`, `.github/branch-protection.md`, `.github/CODEOWNERS`, `.github/scripts/**`, `.github/schemas/**`, `AGENTS.md`, `agents-addendum.md`, `.agents/**`, `.exceptions/**`, `workflows/**`, `scripts/**`, `package.json`, `package-lock.json`, `requirements-ci.txt`, `.kilo/**`, plus this feature's governance schema copy path (`specs/001-agent-operating-guidelines/**`).

## Failure-Mode Expectations (validated in quickstart)

| Probe | Expected outcome |
|---|---|
| Managed block, pin, kit file, or prompt altered/missing | `agent-setup.sh check` exits non-zero naming `<file>:<rule>:<fix>` |
| Placeholder left in the local region | placeholder scan fails; `check-docs`/review catches structure drift |
| Markdownlint rule violated | `lint:docs` fails naming rule + location |
| Relative link broken in the seven-file set | `link-check` (CI) fails; local lychee equivalent when installed |
| Approved ledger entry past `expires` | `check:ledger` fails naming the file and rule |
| Schema copies differ | `check-docs` fails with `schema-drift` |
| Ruff/ty/pytest/bandit/pip-audit finding | corresponding `gates` step fails with rule + location |
| Secret committed | `secrets`/`secret-scan` fail; never waivable via the ledger |
