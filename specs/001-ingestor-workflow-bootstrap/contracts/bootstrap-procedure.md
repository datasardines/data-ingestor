# Contract: Governed Repository Bootstrap Procedure for data-ingestor

**Feature**: [../spec.md](../spec.md) | **Plan**: [../plan.md](../plan.md) | **Date**: 2026-12-27

Repeatable procedure for initializing this repository from the canonical Data Sardines standard and repairing/completing a partially bootstrapped state. Adapted from `../infrastructure/specs/003-agents-bootstrap-alignment/contracts/bootstrap-procedure.md`; product-specific Terraform/deployment steps are intentionally absent. All steps run in the reviewed change branch `chore/ingestor-workflow-bootstrap`; nothing is committed, pushed, or opened as a PR during implementation (CTO approval gate). Cross-repo verification must never depend on sibling checkouts at gate time — everything needed is committed in this repository (FR-003).

## Step 1 — Prepare the reviewed change (already satisfied)

- **Prerequisites**: maintainer-approved branch cut from current `main`.
- **State**: branch `chore/ingestor-workflow-bootstrap` checked out (name matches VCS-03 `type/short-description`); existing files: `README.md`, `.gitignore`, `.kilo/commands/speckit.*.md`, `.specify/**`, `specs/001-ingestor-workflow-bootstrap/**`.
- **Verification**: `git status` shows only the feature/planning artifacts as untracked; base diff is current `main` (`080467a Initial commit`).

## Step 2 — Pin the standard v1.2.0 and install the kit

- **Prerequisites**: Python 3.12+, git, network access to `github.com/datasardines/agents` (planning/implementation time only; never needed again at gate time).
- **Actions**:
  1. Re-verify the pin target: `git -C ../agents fetch origin && git -C ../agents rev-parse origin/main` must equal `1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a`, and `git -C ../agents show origin/main:AGENTS.md` must carry `| Version | 1.2.0 |`. Confirm no upstream `v1.2.0` tag/release exists (`git -C ../agents tag -l`, `gh release list -R datasardines/agents`). Stop and escalate to the CTO if origin/main moved past the pinned commit or a v1.2.0 release appeared (prefer the published release then).
  2. Build the deterministic release bundle in a temp copy:
     ```sh
     WORK=$(mktemp -d /tmp/ds-agents-v1.2.0.XXXX)
     git clone ../agents "$WORK/agents"
     git -C "$WORK/agents" checkout --detach 1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a
     git -C "$WORK/agents" tag v1.2.0
     python3 "$WORK/agents/kit/agent-setup.py" release-bundle \
       --tag v1.2.0 --commit 1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a \
       --previous-ref none --out "$WORK/dist"
     ```
     (`release-bundle` requires a clean tree and the tag to match the `Version` row; output: `datasardines-agents-kit-v1.2.0.tar.gz`, `manifest.json` with per-file SHA-256s and `bundle_sha256`, `notes.md`.)
  3. Initialize this repository from the bundle:
     ```sh
     mkdir "$WORK/bundle" && tar -xzf "$WORK/dist/datasardines-agents-kit-v1.2.0.tar.gz" -C "$WORK/bundle"
     python3 "$WORK/bundle/kit/agent-setup.py" init --repo <abs path to this repo> --name data-ingestor
     ```
  4. Verify installed state: `./.agents/kit/agent-setup.sh check` prints `AGENTS.md OK: standard v1.2.0, <N> bytes, <M> bytes headroom` with `M ≥ 1024`.
- **Outputs**: `AGENTS.md` (managed block + local scaffold), `.agents/standard.json`, `.agents/kit/**`, `.kilo/commands/agents.{init,addendum,verify}.md`, `scripts/agent-git-setup.sh`, `scripts/gh_token.py`, `.env.example`.
- **Verification**: rerunning `init` with unchanged inputs is byte-identical; no reference resolves to a sibling clone or machine-local path (managed-block links are canonical blob URLs); `.env` still absent.
- **Idempotency**: rerunning Step 2 on a valid pinned repository is a no-op; never reinitialize a valid repository just to fix local content. There is no existing unmarked `AGENTS.md`, so the migration path is not exercised.

## Step 3 — Provide repository evidence

- **Prerequisites**: Step 2; the Python scaffold (Phase B) and docs toolchain (Phase C) so every cited command exists.
- **Actions**: rewrite `README.md` (purpose FR-012, first-source boundary FR-013 via blob-URL references per [mock-source-boundary.md](mock-source-boundary.md), out-of-scope statement FR-014, install/verify commands, gate table from [gates.md](gates.md)); draft `agents-addendum.md` per the kit template (link back, pinned `1.2.0`, clause-ID citations, local gate table, escalation rule).
- **Verification**: every path, command, and version cited exists in the repository; no fabricated commands; no secrets or client-identifying data; addendum states the pinned version and cites clause IDs (ENF-01).

## Step 4 — Complete local guidance

- **Prerequisites**: Steps 2–3.
- **Actions**: apply `/agents.init` rules to the local region of root `AGENTS.md`: replace every `[PLACEHOLDER: …]` with evidence-backed content (product summary, stack line, gate pointers); leave nothing unresolved; do not edit the managed block, marker lines, or `.agents/standard.json`. Local region uses plain lines only (no extra H2/H3 — `check-docs.py` heading-set constraint).
- **Outputs**: completed local region.
- **Verification**: zero `[PLACEHOLDER:…]`/`[NEEDS CLARIFICATION:…]` markers; every value traces to a repository file; kit check reports `v1.2.0` and ≥ 1024 bytes headroom; structure check passes.

## Step 5 — Vendor required linked operational artifacts

- **Prerequisites**: Step 2 (bundle or extracted copy accessible).
- **Actions**:
  - copy canonical `workflows/git/workflow.md` byte-identical from the v1.2.0 source to the same path;
  - create `.exceptions/README.md` (adapted from `../infrastructure`, provenance = canonical v1.2.0) and vendor the exception-ledger schema byte-identical at both `.github/schemas/exception-ledger.schema.json` and `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json`;
  - confirm the kit already installed `scripts/agent-git-setup.sh`, `scripts/gh_token.py`, `.env.example`; add `.kilo/instructions/agent-git.md` and `.kilo/kilo.jsonc` adapted from `../infrastructure`;
  - verify `.gitignore` already excludes `.env` (it does — no change).
- **Outputs**: workflow guide, exception ledger entry point + schema copies, agent identity instruction files.
- **Verification**: links resolve offline (relative) or are documented remote references (blob URLs); scripts run only with user-supplied env values; no real credentials committed; `check-docs.py` recognizes the vendored workflow guide and identical schema copies.

## Step 6 — Add governance and ownership records

- **Prerequisites**: Steps 2–5.
- **Actions**:
  - replace `.specify/memory/constitution.md` with the ratified Data Ingestor Constitution (v1.0.0, ratified 2026-12-27; principles consistent with the pinned standard; governance defers to it);
  - add `.github/CODEOWNERS` covering workflows, policy records, standard/kit, exception ledger, workflow guide, agent scripts, and the vendored schema path; owner `@bendlikeabamboo` with the documented no-team-handle caveat;
  - add `.github/branch-protection.md` per the record contract in [gates.md](gates.md), including the read-only live probe (rulesets `[]`, classic protection 404 on `main`, public repo) recorded as remediation input, host enablement marked **unverified pending maintainer action**, and the forbidden-action verification matrix.
- **Outputs**: ownership and host-policy records; ratified constitution.
- **Verification**: record lists every required check emitted by the workflow files; CODEOWNERS covers all policy paths; host-only settings clearly marked unverified; no fabricated approvals; no exception entries created (empty ledger).

## Step 7 — Add local tool configuration and documentation checks

- **Prerequisites**: Steps 3–6.
- **Actions**: add pinned tool manifests and configs (`package.json`, generated `package-lock.json`, `.markdownlint.json`, `requirements-ci.txt`); vendor `.github/scripts/check-docs.py`, `check-ledger.py`, `check-ledger.sh` with ruff-clean formatting adaptations only (behavior identical); npm scripts `lint:docs`, `check:docs`, `check:ledger`, `check:standards`; document local equivalents in `README.md`/`agents-addendum.md`.
- **Outputs**: pinned local toolchain and scripts.
- **Verification**: `npm ci` succeeds from the lockfile; `uv sync --locked` succeeds; local commands reproduce gate behavior; lint/structure/ledger/standards commands pass on the bootstrapped tree.

## Step 8 — Add required quality and security automation

- **Prerequisites**: Steps 2–7.
- **Actions**: add `.github/workflows/docs-quality.yml` (jobs `markdown-lint`, `link-check`, `structure-and-clause-check`, `exception-ledger`, `standards-check`), `.github/workflows/quality.yml` (jobs `gates`, `secrets`), `.github/workflows/security.yml` (jobs `secret-scan`, `component-analysis`, `static-security`; triggers `pull_request`, `push` main, `merge_group`, weekly `schedule`); all actions pinned to the sibling-verified full-length SHAs, `permissions: contents: read`, no `continue-on-error`.
- **Outputs**: required gate workflows.
- **Verification**: all three workflows trigger on `pull_request`, `push` to `main`, and `merge_group`; `quality.yml` and `security.yml` also carry the weekly schedule; check names match the policy record exactly; no gate is skipped or advisory.

## Step 9 — Host protections (NOT performed by the implementation)

- **Status**: recorded only. The implementation applies **no** rulesets, required-check lists, tag rules, or merge-method changes on the host (resolved clarification). `.github/branch-protection.md` lists the exact settings a maintainer must apply, the read-only probe evidence, and the verification matrix. Live-host enablement stays unverified; the CTO/maintainer owns enabling and verifying (matrix on a scratch repo), after which `Last verified` may be updated.
- **Exception rule**: no exception entries are created for the unapplied host controls; they are listed for human action, never self-approved, and waive nothing.

## Step 10 — Run local gates and verification

- **Prerequisites**: Steps 3–8.
- **Actions**: run every gate in [gates.md](gates.md) local table, `./.agents/kit/agent-setup.sh check`, idempotency replay (Step 2 rerun → byte-identical), failure-mode probes from [gates.md](gates.md), placeholder scan, and trigger-vs-record consistency check; then `/agents.verify` for the read-only compliance audit.
- **Outputs**: pass evidence per gate; audit separating verified, breached, and unverifiable items (host controls expected under unverifiable).
- **Verification**: all runnable local gates pass; zero placeholders; zero unrecorded breaches; every remaining item marked unverifiable and assigned for human confirmation (SC-006).

## Step 11 — Review, integrate, and follow up (CTO-gated)

- **Prerequisites**: Step 10 pass evidence; CTO approval to commit/publish.
- **Actions**: commit in Conventional Commits style (`chore/ingestor-workflow-bootstrap` work), publish via the agent publishing identity (`source scripts/agent-git-setup.sh` first), open one PR stating intent, reason, risk, verification, rollback; independent code-owner review; squash merge after all ten required checks pass; delete the branch.
- **Verification**: linear history; required checks green on the PR; no self-approval; host-protection follow-up recorded as the maintainer action item.

## Gap Register (planning-time state → closure artifact)

| # | Gap (current repo) | Affected obligations | Closure artifact / check |
|---|---|---|---|
| 1 | No root `AGENTS.md`, pin, kit, prompts | FR-001, FR-002, ENF-01 | Step 2/4; kit check + check-docs |
| 2 | Placeholder `README.md` (two lines), no command source of truth | FR-012, FR-004, DOCS-01 | Step 3; lint/link/structure checks |
| 3 | No exception ledger entry point/schema | FR-008, ENF-04/05/06 | Step 5; `check:ledger` + `exception-ledger` job |
| 4 | No vendored git workflow guide | FR-011, VCS clauses | Step 5; structure check |
| 5 | No branch-protection record or tag decision | FR-009, VCS-18–VCS-24 | Step 6; record review |
| 6 | No code-ownership rules | FR-009 (review policy), VCS-06 | Step 6; CODEOWNERS |
| 7 | No docs-quality gates | FR-004, FR-005, AUTO-01–AUTO-08 | Step 7/8; five docs-quality jobs |
| 8 | No Python scaffold → quality gates vacuous | FR-004 (code gates), clarification | Phase B; `gates` job |
| 9 | No security gates or recurring scans | FR-005, SEC-01–SEC-04 | Step 8; security.yml + schedule |
| 10 | No pinned local toolchain | FR-004, AUTO-06 | Step 7; npm/uv lockfiles |
| 11 | No agent publishing identity or `.env` posture | FR-010, VCS-17 | Steps 2/5; kit check credential rules |
| 12 | Placeholder constitution | FR-007, clarification | Step 6; verify audit |
| 13 | Host protections unapplied | FR-009, ENF-03 | Step 9 — open, maintainer action; recorded unverified, waives nothing |

Rows 1–12 close with repository artifacts verifiable locally. Row 13 stays open by design until the maintainer applies and verifies host settings.
