# Sprint Plan: Ingestor Workflow Bootstrap

**Date**: 2026-12-27
**Branch**: `chore/ingestor-workflow-bootstrap`
**Feature**: `specs/001-ingestor-workflow-bootstrap`

## Goals

1. Bootstrap `data-ingestor` to the current Data Sardines way of working, matching sibling products `data-producer` and `infrastructure`.
2. Record the product starting point: the Data Sardines ingestor, consuming multiple sources with the `data-producer` mock datasource first.
3. Implement no real ingestion behavior; keep existing repository history and compatible files.

## Backlog (ordered)

| Order | Item | Rationale | Status |
|-------|------|-----------|--------|
| 1 | Issue/spec `001-ingestor-workflow-bootstrap` | Only open request; blocks all future product work | Spec written, clarifying |

## Scope and Acceptance Criteria

- Root `AGENTS.md` initialized from the current canonical standard (`v1.2.0`, `origin/main` of `../agents`), pin in `.agents/standard.json`, kit and prompts installed; offline check passes.
- Evidence-backed local guidance, `README.md`, `agents-addendum.md`.
- Governance artifacts: `.specify/memory/constitution.md`, `.exceptions/` + schema, `workflows/git/workflow.md`, `.github/CODEOWNERS`, `.github/branch-protection.md`, agent publishing identity scripts, `.env.example`, `.kilo/instructions/agent-git.md`, `.kilo/kilo.jsonc`.
- Local gate toolchain and scripts: `package.json` + lockfile, `.markdownlint.json`, `requirements-ci.txt`, `.github/scripts/` (check-docs, check-ledger), npm scripts.
- Python 3.14/uv minimal project scaffold so formatting, lint, types, SCA, SAST, and tests gates are real and pass; no ingestion behavior.
- Workflows: `docs-quality.yml` (markdown-lint, link-check, structure-and-clause-check, exception-ledger, standards-check), `quality.yml` (gates, secrets), `security.yml` (secret-scan, component-analysis, static-security with weekly schedule).
- All local gates pass; host protections recorded as unverified pending maintainer action (not applied by the agent).

## Clarifications (resolved by PO)

- Standard version: `v1.2.0` from canonical `datasardines/agents` `origin/main` (`1115e1b`); the release tag/bundle is not yet published, so the deterministic release bundle is built from a clean local checkout for initialization.
- Stack: Python 3.14 with `uv`, matching sibling `data-producer`; minimal package scaffold only.
- Docs toolchain: Node.js npm scripts mirroring `infrastructure` (markdownlint-cli2, ajv-cli, ajv-formats); Python 3.12 for structure/ledger scripts.
- Branch protection: record required checks and host settings; do not apply host rulesets during implementation; report to CTO.
- Committing, pushing, opening a PR: pending CTO approval after verification.

## Status Log

- 2026-12-27: Spec created; clarify decisions recorded; branch created.
- 2026-12-27: Plan, research, data model, contracts, quickstart, and tasks generated.
- 2026-12-27: Implementation phases A–E completed via subagents; Phase F verified locally.
  - All local gates green: kit check (`standard v1.2.0`, 31,737 bytes, 1,031 headroom), `npm ci`, `lint:docs`, `check:docs`, `check:ledger`, `check:standards`, `uv sync --locked`, ruff format/check, ty, pip-audit, bandit, pytest, gitleaks.
  - Failure-mode probes pass in scratch: managed-block tamper (`AGENTS.md:block-hash-mismatch`), expired approved exception (blocks), schema drift (`schema-drift`).
  - Not machine-verified locally: lychee link-check (not installed), Trivy component analysis and Semgrep static security (not installed; documented optional). CI workflows enforce them.
  - Host protections recorded only; live probe: rulesets `[]`, classic branch protection 404, repo public. Maintainer action pending.
  - Verification fixes applied: `pyproject.toml` ruff `extend-exclude` adds `scripts/gh_token.py` (vendored kit file must stay byte-identical); `.gitignore` adds `node_modules/`; quickstart/tasks grep wording corrected for multi-line YAML.
  - Pending CTO approval: commit, push, PR, host protection enablement.
- 2026-12-27: Not done / follow-ups:
  - Live host rulesets/required checks/tag rules need maintainer application (repo public so rulesets available).
  - Platform Engineering has no published `v1.2.0` release tag/bundle yet; pin records ref `v1.2.0` at commit `1115e1b…` built from origin/main.
  - Real ingestion work (first source integration with data-producer mock datasource) is deferred to the next feature.
