# Tasks: Ingestor Workflow Bootstrap and Product Starting Point

**Feature**: `specs/001-ingestor-workflow-bootstrap/` | **Branch**: `chore/ingestor-workflow-bootstrap`

**Input**: Design documents from `/specs/001-ingestor-workflow-bootstrap/`

**Prerequisites**: [plan.md](plan.md) (required — includes the Phase Mapping A–F), [spec.md](spec.md) (required — user stories US1–US4), [research.md](research.md) (decisions D1–D12), [data-model.md](data-model.md) (entities 1–12), [contracts/bootstrap-procedure.md](contracts/bootstrap-procedure.md) (Steps 1–11), [contracts/gates.md](contracts/gates.md) (workflows, check names, local command set), [contracts/mock-source-boundary.md](contracts/mock-source-boundary.md) (first-source boundary), [quickstart.md](quickstart.md) (Scenarios 1–12)

**Tests**: `tests/unit/test_package.py` (package smoke test) is an explicitly requested deliverable of the Python scaffold (plan Phase B / research D3); ledger-expiry behavior is covered by `check-ledger.py` semantics plus quickstart failure-mode probes, not by test files.

**Organization**: Tasks follow the plan's six implementation phases A–F (plan.md "Implementation Phase Mapping"), each ≤ 6 tasks. Story labels map to spec.md user stories: US1 (standard pin, P1), US2 (gates + automation, P1), US3 (governance artifacts, P2), US4 (product purpose / first source, P2).

**Global constraints for every task** (research D12, plan Constraints):
- NO `git add`/`commit`/`push`/PR at any point — all work stays in the working tree on `chore/ingestor-workflow-bootstrap` until CTO approval.
- NO ingestion behavior, storage, HTTP clients, or production data sources (FR-014); synthetic placeholder values only (FR-015).
- Existing files preserved: `README.md` is rewritten only (history intact, base = `080467a Initial commit`), `.gitignore` unchanged (already ignores `.env`), `.kilo/commands/speckit.*.md`, `.specify/**` (except `memory/constitution.md` replacement per FR-007), `specs/**` untouched.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: User story this task serves (US1–US4); verification phase F carries no story label
- Each task lists **Files** (exclusive ownership — parallel groups never touch the same file) and **Acceptance** (verification command(s)/evidence)

## Path Conventions

Single-project repository rooted at `/`: product code `src/data_ingestor/`, tests `tests/unit/`, governance surface at repo root, `.agents/`, `.exceptions/`, `.github/`, `.kilo/`, `workflows/git/`, plus this feature under `specs/001-ingestor-workflow-bootstrap/`.

---

## Phase A — Standard Pin & Kit Init (US1)

**Goal**: Repository carries the pinned Data Sardines Agent Operating Guidelines v1.2.0 (managed block), a valid pin record, installed kit + prompts, an evidence-backed local region, and the addendum draft — verified offline by the kit check (US1, FR-001/002, bootstrap-procedure Steps 2–4).

**Independent Test**: quickstart Scenario 1 in a fresh clone: `./.agents/kit/agent-setup.sh check` exits 0 reporting `standard v1.2.0` with ≥ 1024 bytes headroom, no sibling repos or network needed.

**File ownership (Phase A)**: `AGENTS.md`, `.agents/**`, `.kilo/commands/agents.*.md`, `scripts/agent-git-setup.sh`, `scripts/gh_token.py`, `.env.example`, `agents-addendum.md` (draft only; finalized in Phase D). No other phase may edit these files (D finalizes the addendum only after A completes).

- [x] T001 [US1] Re-verify pin target and build the deterministic v1.2.0 release bundle in /tmp per [contracts/bootstrap-procedure.md](../../specs/001-ingestor-workflow-bootstrap/contracts/bootstrap-procedure.md) Step 2.1–2.2 (research D1): `git -C ../agents fetch origin && git -C ../agents rev-parse origin/main` must equal `1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a`; `git -C ../agents show origin/main:AGENTS.md` must carry `| Version | 1.2.0 |`; confirm no upstream `v1.2.0` tag/release (`git -C ../agents tag -l`, `gh release list -R datasardines/agents`) — stop and escalate to the CTO if origin/main moved or a release appeared. Then: clone `../agents` to `$WORK`, `checkout --detach 1115e1b3…`, `tag v1.2.0`, run `python3 $WORK/agents/kit/agent-setup.py release-bundle --tag v1.2.0 --commit 1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a --previous-ref none --out $WORK/dist`.
  - **Files**: none in this repository (temp `/tmp` only)
  - **Acceptance**: `$WORK/dist/datasardines-agents-kit-v1.2.0.tar.gz`, `manifest.json` (per-file SHA-256 + `bundle_sha256`), `notes.md` exist; `release-bundle` exited 0 (clean tree, tag matches the `Version` row). Keep `$WORK` for T002/T012.
- [x] T002 [US1] Extract the bundle and initialize this repository (bootstrap-procedure Step 2.3, research D2): `mkdir $WORK/bundle && tar -xzf $WORK/dist/datasardines-agents-kit-v1.2.0.tar.gz -C $WORK/bundle && python3 $WORK/bundle/kit/agent-setup.py init --repo <abs repo root> --name data-ingestor`. Init writes exactly: `AGENTS.md` (managed `<!-- BEGIN datasardines:standard v1.2.0 -->` block + local scaffold, H1 `# data-ingestor Agent Guide` per data-model.md Entity 1), `.agents/standard.json` (data-model.md Entity 2: `schema_version` = 1, `mode` = `vendored-managed-block`, `kit_version` = `1.2.0`, `standard_version` = `1.2.0`, `ref` = `v1.2.0`, `commit` = `1115e1b3…`, 64-hex `standard_sha256`), `.agents/kit/**` (manifest, entrypoint, implementation, templates, script snapshots, `.env.example` snapshot — Entity 3), `.kilo/commands/agents.{init,addendum,verify}.md`, executable `scripts/agent-git-setup.sh` + `scripts/gh_token.py` (Entity 10), root `.env.example` (kit placeholders `GH_APP_ID`/`GH_INSTALLATION_ID`/`GH_APP_PEM_PATH`/`GH_APP_SLUG` only).
  - **Files**: `AGENTS.md` (scaffold), `.agents/standard.json`, `.agents/kit/**`, `.kilo/commands/agents.{init,addendum,verify}.md`, `scripts/agent-git-setup.sh`, `scripts/gh_token.py`, `.env.example`
  - **Acceptance**: `./.agents/kit/agent-setup.sh check` exits 0; `test -x scripts/agent-git-setup.sh scripts/gh_token.py`; `cat .agents/standard.json` matches the expected pin shape (research D2); `git status --porcelain .env` is empty (`.env` absent, never created); no managed-block link resolves to a sibling path or machine-local path (canonical blob URLs).
- [x] T003 [US1] Complete the local region of `AGENTS.md` with evidence-backed values per `/agents.init` rules and research D11 (data-model.md Entity 1): replace every `[PLACEHOLDER: …]` — product summary (the Data Sardines ingestor; first product marking the start of Data Sardines work; consumes from multiple sources, first = mock datasource from data-producer), stack line (Python 3.14/uv; `src/data_ingestor/`; scaffold-only), gate pointers (addendum table + `npm run` commands + `./.agents/kit/agent-setup.sh check`), pointer lines to `README.md` and `agents-addendum.md`. Plain lines/lists only — **no local H2/H3** (check-docs heading-set constraint). Never edit the managed block, marker lines, or `.agents/standard.json`. Gate pointers cite the command names fixed by [contracts/gates.md](../../specs/001-ingestor-workflow-bootstrap/contracts/gates.md); the commands themselves are installed by Phases B/C — their existence is proven end-to-end in Phase F, so A does not wait for B/C.
  - **Files**: `AGENTS.md` (local region only, outside markers)
  - **Acceptance**: `grep -nE '\[PLACEHOLDER:|\[NEEDS CLARIFICATION:' AGENTS.md` exits 1 (no output); `head -1 AGENTS.md` = `# data-ingestor Agent Guide`; `grep -c 'BEGIN datasardines:standard v1.2.0' AGENTS.md` = 1; `./.agents/kit/agent-setup.sh check` exits 0 with headroom ≥ 1024 bytes and total ≤ 32768 bytes; every stated value traces to a repository file or contract (FR-002, SC-002).
  - **Depends**: T002
- [x] T004 [US1] Prove idempotency and local-content survival (quickstart Scenario 3; spec acceptance 1.3): clone this repository (with the completed local region) to a scratch dir, re-run the T002 init from the same bundle against the scratch clone, then `diff <scratch>/AGENTS.md AGENTS.md` and `diff -r <scratch>/.agents .agents` — all managed files byte-identical, local region untouched, nothing lost. Delete the scratch copy afterwards.
  - **Files**: none changed in this repository (scratch copy only)
  - **Acceptance**: both diffs empty; second consecutive init run is a no-op (bootstrap-procedure Step 2 idempotency rule).
  - **Depends**: T003
- [x] T005 [P] [US1] Draft `agents-addendum.md` from the kit template `.agents/kit/templates/addendum.md.tmpl` and `/agents.addendum` rules (data-model.md Entity 4): link back to `AGENTS.md`, pinned version statement `1.2.0`, clause-ID citations (`AUTO-01`, `AUTO-06`, `SEC-04`, `SEC-08`, `VCS-22`, `ENF-01`) for every local narrowing, local gate table mirroring the local command table in [contracts/gates.md](../../specs/001-ingestor-workflow-bootstrap/contracts/gates.md), escalation rule; no redefinition or contradiction of the standard.
  - **Files**: `agents-addendum.md`
  - **Acceptance**: pinned-version line equals `.agents/standard.json` `standard_version`; every cited clause ID exists in the pinned standard block; gate-table rows equal the contracts/gates.md local table; no unresolved template markers.
  - **Depends**: T002 (parallel with T003/T004 — disjoint file)

**Checkpoint**: `./.agents/kit/agent-setup.sh check` exits 0 reporting `standard v1.2.0` with ≥ 1024 bytes headroom; pin/kit/prompt/addendum files in place; re-init is byte-identical.

---

## Phase B — Python Scaffold (US2)

**Goal**: Minimal importable Python 3.14/uv package so the quality gates are real and passing (US2, research D3; no ingestion behavior — FR-014).

**Independent Test**: quickstart Scenario 7 — `uv sync --locked` then ruff/ty/pip-audit/bandit/pytest all exit 0.

**File ownership (Phase B)**: `pyproject.toml`, `.python-version`, `src/data_ingestor/**`, `tests/**`, `uv.lock`. No other phase may edit these files.

- [x] T006 [P] [US2] Create `pyproject.toml` and `.python-version` mirroring `../data-producer/pyproject.toml` conventions (research D3): project `data-ingestor`, `version = "0.1.0"`, `requires-python = ">=3.14,<3.15"`, **no runtime dependencies**; dev group with `ruff`, `ty`, `pip-audit`, `bandit`, `pytest`, `pyyaml==6.0.4`, `jsonschema` (no `pre-commit`); build backend `uv_build>=0.13.7,<0.14.0`; `[tool.ruff]` `target-version = "py314"`, `line-length = 88`, `extend-exclude = [".specify", ".agents"]`, lint `select = ["E", "F", "I", "UP", "B"]`; `[tool.ty]` python-version 3.14; `[tool.pytest.ini_options]` `testpaths = ["tests"]` with the `slow` marker convention; `[tool.bandit]` `exclude_dirs = ["tests", ".venv"]`. `.python-version` contains `3.14`.
  - **Files**: `pyproject.toml`, `.python-version`
  - **Acceptance**: field-by-field comparison against `../data-producer/pyproject.toml` shows only the product-name/dependency deltas; `python3 -c "import tomllib; tomllib.load(open('pyproject.toml','rb'))"` exits 0.
- [x] T007 [P] [US2] Create `src/data_ingestor/__init__.py` as an importable package marker with **no behavior** (no ingestion, storage, HTTP client, scheduler, queue — FR-014, quickstart Scenario 11 guard) and `tests/unit/test_package.py` as the package smoke test (import succeeds; package identity/version assertion).
  - **Files**: `src/data_ingestor/__init__.py`, `tests/unit/test_package.py`
  - **Acceptance**: `cat src/data_ingestor/__init__.py` shows marker-only content; `grep -rnE "requests|httpx|aiohttp|sqlite|postgres|boto3|azure" src/ pyproject.toml` has no runtime-dependency hits.
- [x] T008 [US2] Generate `uv.lock` and prove the Python gates (quickstart Scenario 7): `uv sync` (writes committed `uv.lock`), then `uv sync --locked`, `uv run ruff format --check .`, `uv run ruff check .`, `uv run ty check src tests`, `uv export --format requirements-txt --no-emit-project --output-file /tmp/req.txt && uv run pip-audit -r /tmp/req.txt`, `uv run bandit -c pyproject.toml -r src -ll`, `uv run pytest`.
  - **Files**: `uv.lock`
  - **Acceptance**: every command exits 0; `pytest` collects `tests/unit/test_package.py`; `git status` shows `uv.lock` present but uncommitted (D12 no-commit posture). These exact commands become the `gates` job steps in T019 (AUTO-06).
  - **Depends**: T006, T007

**Checkpoint**: full Python gate set green; `uv.lock` reproducibly locks the dev toolchain; package importable with zero behavior.

---

## Phase C — Docs/Governance Toolchain (US2)

**Goal**: npm + Python local toolchain mirroring `../infrastructure` so the docs/structure/ledger/standards gates run identically locally and in CI (US2, research D4/D5).

**Independent Test**: `npm ci` succeeds from the committed lockfile; vendored scripts are behavior-identical to `../infrastructure` and ruff-clean.

**File ownership (Phase C)**: `package.json`, `package-lock.json`, `.markdownlint.json`, `requirements-ci.txt`, `.github/scripts/**`. No other phase may edit these files. Note: creating these files is independent of Phases A/B/D; *running* `check:docs`/`lint:docs` to full pass requires Phase A (`AGENTS.md`), Phase B (ruff config), and Phase D (seven-file Markdown set) artifacts — full proof is a Phase F task.

- [x] T009 [P] [US2] Create `package.json` (private; devDependencies `ajv-cli 5.0.0`, `ajv-formats 3.0.1`, `markdownlint-cli2 0.24.2`; scripts `lint:docs`, `check:docs`, `check:ledger`, `check:standards` mirroring `../infrastructure/package.json`, where `check:docs` wraps `python3 .github/scripts/check-docs.py AGENTS.md workflows/git/workflow.md`); copy `.markdownlint.json` verbatim from `../infrastructure`; copy `requirements-ci.txt` verbatim (`pyyaml==6.0.4`, `semgrep==1.189.0`).
  - **Files**: `package.json`, `.markdownlint.json`, `requirements-ci.txt`
  - **Acceptance**: field-by-field comparison against `../infrastructure` equivalents shows only repo-specific file-set adjustments defined by [contracts/gates.md](../../specs/001-ingestor-workflow-bootstrap/contracts/gates.md) (seven-file Markdown set: `AGENTS.md README.md agents-addendum.md .github/branch-protection.md workflows/git/workflow.md .exceptions/README.md .kilo/instructions/agent-git.md`); script names/prereqs match the Local Reproducibility Contract exactly.
- [x] T010 [P] [US2] Vendor `.github/scripts/check-docs.py`, `.github/scripts/check-ledger.py`, `.github/scripts/check-ledger.sh` from `../infrastructure` with **mechanical ruff-clean adaptations only** (research D5): import order, line length ≤ 88, formatting. No rule, message, exit-code, or path changes; `SCHEMA_COPIES` already matches the resolved paths (`.github/schemas/…` + `specs/001-agent-operating-guidelines/…`).
  - **Files**: `.github/scripts/check-docs.py`, `.github/scripts/check-ledger.py`, `.github/scripts/check-ledger.sh`
  - **Acceptance**: semantic diff vs `../infrastructure` shows only formatting-level deltas; once Phase B's `pyproject.toml` exists, `uv run ruff format --check .github/scripts && uv run ruff check .github/scripts` exits 0 (defer this specific run to Phase F if B has not landed yet).
- [x] T011 [US2] Run `npm install` to generate `package-lock.json` (pinned; committed artifact per plan, no commit action per D12) and prove `npm ci` works from it; smoke-run the npm scripts whose inputs exist at this point (`check:standards` needs Phase A's kit; `lint:docs`/`check:docs` need Phase A+D files; `check:ledger` needs Phase D's `.exceptions/README.md` — report which passed and defer the rest to Phase F).
  - **Files**: `package-lock.json`
  - **Acceptance**: `npm ci` exits 0 from the lockfile; pinned versions in `package-lock.json` match `package.json` exactly (CI runs `npm ci` in three jobs — research D4).
  - **Depends**: T009, T010

**Checkpoint**: `npm ci` reproducible; vendored checks behavior-identical and ruff-clean; npm script names locked to the gate contract.

---

## Phase D — Governance Artifacts (US1, US3, US4)

**Goal**: Vendored linked artifacts, exception ledger entry point, ratified constitution, finalized addendum, product-purpose README, ownership + branch-protection records, and agent identity wiring (US1/US3/US4, FR-006/007/008/009/010/011/012/013; bootstrap-procedure Steps 3, 5, 6).

**Independent Test**: quickstart Scenarios 2, 11, 12 greps + `sha256sum` equality of the vendored copies; governance files carry zero placeholders and no secrets.

**File ownership (Phase D)**: `workflows/git/workflow.md`, `.github/schemas/**`, `specs/001-agent-operating-guidelines/**`, `.exceptions/**`, `.specify/memory/constitution.md`, `agents-addendum.md` (finalize), `README.md`, `.github/CODEOWNERS`, `.github/branch-protection.md`, `.kilo/instructions/**`, `.kilo/kilo.jsonc`. Disjoint from A/B/C/E ownership; `agents-addendum.md` handoff from A is safe because D depends on A. All D tasks are mutually parallel (disjoint files) after Phase A completes.

- [x] T012 [P] [US1] Vendor the linked operational artifacts (bootstrap-procedure Step 5; data-model.md Entities 7, 8, 10): copy `workflows/git/workflow.md` **byte-identical** from the v1.2.0 bundle (`$WORK/bundle`/agents checkout from T001); vendor the exception-ledger schema byte-identical at BOTH `.github/schemas/exception-ledger.schema.json` and `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json` (bundle linked file `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json`); add `.kilo/instructions/agent-git.md` and `.kilo/kilo.jsonc` adapted from `../infrastructure` (anchor link target `#agent-publishing-identity` exists in the vendored v1.2.0 workflow guide).
  - **Files**: `workflows/git/workflow.md`, `.github/schemas/exception-ledger.schema.json`, `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json`, `.kilo/instructions/agent-git.md`, `.kilo/kilo.jsonc`
  - **Acceptance**: `sha256sum` of both schema copies equal to each other and to the bundle linked file (check-docs `schema-drift` would fail otherwise); `head -1 workflows/git/workflow.md` = `# Git Workflow`; metadata rows present (`Status: active`, `Version: 1.2.0`, `Last amended: 2026-12-25`, `Normative source` → `AGENTS.md`) with the exact 19-H2 sequence incl. `### Agent Publishing Identity` (data-model.md Entity 8); the `#agent-publishing-identity` anchor resolves inside `workflows/git/workflow.md`.
  - **Depends**: T001/T002 (bundle available)
- [x] T013 [P] [US3] Create `.exceptions/README.md` adapted from `../infrastructure` (data-model.md Entity 6; gates.md Exception Ledger Contract): convention; required fields `id` (`EXC-<NNNN>` unique), `clause_id` (`AREA-NN` or `gate:<name>`), `justification` + `remediation_plan` (schema minimum 20 chars), `requested_by`, `approved_by` (= Platform Engineering maintainers, never self-approved), `created`/`expires` (quoted ISO, `expires` strictly after `created`), `status` (`proposed`/`approved`/`expired`/`revoked`); only unexpired `approved` entries waive; secret findings never waivable; validation commands (`npm run check:ledger`); schema provenance = canonical `datasardines/agents` v1.2.0 linked file. **Zero entries** — create no `EXC-*.yaml` files.
  - **Files**: `.exceptions/README.md`
  - **Acceptance**: `npm run check:ledger` exits 0 printing `.exceptions: no exception entries; schema validation skipped` (run after T011; empty ledger is the correct initial state per spec edge case); `ls .exceptions` shows only `README.md`.
- [x] T014 [P] [US3] Replace `.specify/memory/constitution.md` (currently the unratified `[PRINCIPLE_1_NAME]` placeholder) with the ratified **Data Ingestor Constitution** (FR-007; data-model.md Entity 5): title `Data Ingestor Constitution`; principles covering source-contract-first integration, schema-validated ingestion boundaries, test-first, simplicity/observability, synthetic-data-only, and the no-ingestion-in-bootstrap constraint; governance section deferring to the pinned standard v1.2.0 (ENF-01, ENF-14 — the standard prevails on conflict) with amendment/versioning policy; footer `Version: 1.0.0 | Ratified: 2026-12-27 | Last Amended: 2026-12-27`.
  - **Files**: `.specify/memory/constitution.md`
  - **Acceptance**: footer records version + ratification + last-amended; `grep -nE '\[(PRINCIPLE|SECTION|GOVERNANCE|CONSTITUTION|RATIFICATION|LAST_AMENDED)'` finds nothing; principles contain no contradiction with the pinned standard clauses (verify-audit criteria).
- [x] T015 [P] [US1] Finalize `agents-addendum.md` (completes the T005 draft, research D7): confirm the gate table rows exactly match the contracts/gates.md local command table AND the commands installed by Phases B/C; link-back anchor resolves; clause citations limited to IDs present in the pinned standard; escalation rule present; no redefinition/contradiction.
  - **Files**: `agents-addendum.md`
  - **Acceptance**: pinned-version statement = `1.2.0`; table comparison against contracts/gates.md shows zero deltas; every relative link resolves inside the repository (offline rule); no `[NEEDS CLARIFICATION:…]` markers.
  - **Depends**: T005 (Phase A)
- [x] T016 [P] [US4] Rewrite `README.md` (FR-012/013/014; bootstrap-procedure Step 3; research D7/D10): preserve the H1 `# data-ingestor` and keep the existing one-line description ("Data Sardines OPC Data Ingestor") in substance; state product purpose (Data Sardines ingestor; first product marking the start of Data Sardines work) and multi-source direction; document the first-source boundary per [contracts/mock-source-boundary.md](../../specs/001-ingestor-workflow-bootstrap/contracts/mock-source-boundary.md) — clock-advancing deterministic mock datasource, `GET /health`, SolisCloud-compatible endpoints, response envelope, cursor pagination, auth layers — by canonical GitHub blob-URL reference to data-producer (never `../data-producer/…` relative links, no contract duplication); explicit out-of-scope statement (no ingestion/storage/production sources; real work follows this setup); install/verify commands; the full local gate command table from contracts/gates.md (AUTO-06).
  - **Files**: `README.md`
  - **Acceptance**: `grep -nE "data-producer|mock datasource|SolisCloud" README.md` hits (Scenario 11); `grep -n '\.\./data-producer' README.md` finds nothing; `head -1 README.md` = `# data-ingestor`; every documented command exists in the repository (proven end-to-end in Phase F); zero placeholders/secrets.
- [x] T017 [P] [US3] Create the governance and ownership records (bootstrap-procedure Step 6; research D8): `.github/branch-protection.md` per the gates.md Branch Protection Policy Record Contract items 1–10 — required-check table listing all **ten** names (`markdown-lint`, `link-check`, `structure-and-clause-check`, `exception-ledger`, `standards-check`, `gates`, `secrets`, `secret-scan`, `component-analysis`, `static-security`) with trigger/merge-group consistency statement; default-branch ruleset table + classic fallback; merge-queue decision (strict up-to-date fallback); tag/release decision (**no release process exists** — recorded decision + recipe); metadata/signing decisions; automation controls; bypass/break-glass; rollout limitations; forbidden-action verification matrix; **read-only live probe recorded as remediation input, never verification**: `gh api repos/datasardines/data-ingestor/rulesets` → `[]`, classic branch protection on `main` → HTTP 404, repository public — host enablement marked **unverified pending maintainer action**, `Last verified` = repository-file review date only. And `.github/CODEOWNERS` (research D7): owner `@bendlikeabamboo` with the documented no-team-handle caveat comment, covering at least `.github/workflows/**`, `.github/branch-protection.md`, `.github/CODEOWNERS`, `.github/scripts/**`, `.github/schemas/**`, `AGENTS.md`, `agents-addendum.md`, `.agents/**`, `.exceptions/**`, `workflows/**`, `scripts/**`, `package.json`, `package-lock.json`, `requirements-ci.txt`, `.kilo/**`, `specs/001-agent-operating-guidelines/**`.
  - **Files**: `.github/branch-protection.md`, `.github/CODEOWNERS`
  - **Acceptance**: `grep -cE "^\| \`.github/workflows/" .github/branch-protection.md` ≥ 10; all ten check names present (Scenario 10 grep); probe facts recorded without fabricated approvals; no exception entries created for host gaps (they waive nothing); CODEOWNERS path set matches the gates.md Code Ownership Contract.
  - **Note**: check names are fixed by the gates contract, so D may precede E; Phase E jobs must emit exactly these names (T021 proves the match).

**Checkpoint**: all governance artifacts exist, zero placeholders, schema copies byte-identical, constitution ratified, host posture recorded-but-unverified.

---

## Phase E — Automation Workflows (US2)

**Goal**: Three merge-blocking workflows with pinned SHAs, read-only permissions, no `continue-on-error`, and weekly security recurrence (US2, FR-005; bootstrap-procedure Step 8; research D6).

**Independent Test**: quickstart Scenario 10 greps + job names matching `.github/branch-protection.md` exactly; commands step-for-step identical to the local gate set (AUTO-06).

**File ownership (Phase E)**: `.github/workflows/**` only. E depends on B, C, D (job file lists + commands must exist).

**Action pins (copy verbatim from the sibling files; re-verify at implementation that the siblings still match — rotate in the same change if they moved)**:
- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
- `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`
- `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
- `astral-sh/setup-uv@2a39bcff78b189a5800d31cfcf0205c7a3e8381e`
- `lycheeverse/lychee-action@e7477775783ea5526144ba13e8db5eec57747ce8`
- `aquasecurity/trivy-action@ed142fd0673e97e23eac54620cfb913e5ce36c25`
- `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`
- gitleaks 8.30.1 binary SHA-256 `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb` (quality.yml `secrets` job)
- gitleaks container digest `sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f` (security.yml `secret-scan` job)
- uv `0.13.7`; weekly schedules `cron: "0 3 * * 1"`; no `pull_request_target` anywhere.

- [x] T018 [P] [US2] Create `.github/workflows/docs-quality.yml` mirrored from `../infrastructure/.github/workflows/docs-quality.yml`: jobs named exactly `markdown-lint` (`npm ci; npm run lint:docs`), `link-check` (pinned lychee-action, `--no-progress --offline` over the seven-file Markdown set), `structure-and-clause-check` (setup-python 3.12; `python3 .github/scripts/check-docs.py AGENTS.md workflows/git/workflow.md`), `exception-ledger` (`npm ci`; `pip install pyyaml==6.0.4`; `bash .github/scripts/check-ledger.sh`), `standards-check` (`./.agents/kit/agent-setup.sh check`); triggers `pull_request`, `push` to `main`, `merge_group`; workflow-level `permissions: contents: read` with per-job minimums only; every action pinned per the table above; no `continue-on-error`.
  - **Files**: `.github/workflows/docs-quality.yml`
  - **Acceptance**: five job names present; all action refs `@<40+ hex>`; triggers include all three events; no `continue-on-error`.
  - **Depends**: B, C, D
- [x] T019 [P] [US2] Create `.github/workflows/quality.yml` mirrored from `../data-producer/.github/workflows/quality.yml`: job `gates` (setup-uv pin with uv 0.13.7; `uv sync --locked`; `uv run ruff format --check .`; `uv run ruff check .`; `uv run ty check src tests`; `uv export --format requirements-txt --no-emit-project --output-file "$RUNNER_TEMP/requirements.txt" && uv run pip-audit -r "$RUNNER_TEMP/requirements.txt"`; `uv run bandit -c pyproject.toml -r src -ll`; `uv run pytest`) and job `secrets` (gitleaks 8.30.1 binary downloaded and SHA-256-verified against the pinned hash before use; `detect --source . --redact --verbose`, full history checkout); triggers `push` to `main`, `pull_request` (main), `merge_group`, weekly `schedule: cron "0 3 * * 1"`; `permissions: contents: read`; no `continue-on-error`.
  - **Files**: `.github/workflows/quality.yml`
  - **Acceptance**: `gates` steps match the quickstart Scenario 7 command set step-for-step (AUTO-06); schedule present; gitleaks verified by SHA-256; check names `gates`/`secrets` match the branch-protection record.
  - **Depends**: B, C, D
- [x] T020 [P] [US2] Create `.github/workflows/security.yml` mirrored from `../infrastructure/.github/workflows/security.yml`: jobs `secret-scan` (gitleaks container by pinned digest, full checkout depth, `detect --source=/repo --verbose --redact --exit-code 1`), `component-analysis` (pinned trivy-action, fs scan, severities `HIGH,CRITICAL`, exit code 1), `static-security` (`pip install -r requirements-ci.txt` with pinned semgrep 1.189.0; `semgrep scan --config=p/ci --metrics=off --error --sarif --output=semgrep.sarif`; SARIF upload via pinned upload-artifact); triggers `pull_request`, `push` to `main`, `merge_group`, weekly `schedule: cron "0 3 * * 1"`; `permissions: contents: read`; no `continue-on-error`.
  - **Files**: `.github/workflows/security.yml`
  - **Acceptance**: three job names present; container by digest and actions by full SHA; weekly schedule present; SARIF artifact step pinned.
  - **Depends**: B, C, D
- [x] T021 [US2] Cross-check workflow/record consistency (quickstart Scenario 10): `grep -n "continue-on-error" .github/workflows/*.yml` → no output; `grep -c "^permissions:" .github/workflows/*.yml` totals 3 (one per workflow, each followed by `contents: read`); `grep -n "schedule:" -A1` shows the weekly cron in `quality.yml` + `security.yml` only; every `uses:`/image ref is a full-length SHA or digest (never `@v7`-style tags); the ten job names across the three files match `.github/branch-protection.md` rows exactly; no `pull_request_target`.
  - **Files**: none (verification only; fix any mismatch in the owning workflow file or the record in the same change)
  - **Acceptance**: every Scenario 10 grep matches its expected outcome.
  - **Depends**: T017, T018, T019, T020

**Checkpoint**: three workflows installed, pinned, read-only, merge-blocking, recurring; check names consistent with the record.

---

## Phase F — Verification (all stories; runs last)

**Goal**: Prove every gate from a clean state, exercise failure modes, audit compliance, and separate verified/breached/unverifiable items (bootstrap-procedure Step 10; SC-001…SC-009; US1–US4 acceptance scenarios).

**Independent Test**: all quickstart Scenarios 1–12 pass with the expected outcomes; audit reports zero breached obligations enforceable by repository files (SC-006).

**File ownership (Phase F)**: none — read-only probes plus `/tmp` scratch copies; fixes discovered here are applied in the owning phase's files, then the affected gate re-run.

- [x] T022 Run the full local gate set from a clean state (quickstart Scenarios 1, 2, 5, 6, 7; gates.md local table): `./.agents/kit/agent-setup.sh check`; `npm ci` then `lint:docs`, `check:docs`, `check:ledger`, `check:standards`; `uv sync --locked` + ruff format/lint, ty, pip-audit, bandit, pytest; Scenario 2 greps (managed block count, placeholder scan, H1, `data-producer` citation). Record the documented local-tooling gaps honestly: `lychee` (link check is CI-enforced; optional locally per research D9), `gitleaks`/Trivy (Scenario 8 optional locally) — do not fabricate local passes.
  - **Acceptance**: every runnable gate exits 0; `check:ledger` prints the empty-ledger line; kit check reports `v1.2.0` and ≥ 1024 bytes headroom; any failure is fixed in the owning phase's file and re-run until green.
  - **Depends**: Phases A–E complete
- [x] T023 Idempotency and tamper/failure-mode probes in `/tmp` scratch copies, reverted after observing (quickstart Scenarios 3, 4, 9): re-init byte-identical; append `tampered\n` to scratch `AGENTS.md` → `agent-setup.sh check` exits 1 with `<file>:<rule>:<fix>` (e.g. `AGENTS.md:block-hash-mismatch`); trailing-hard-tab line → `lint:docs` names rule + file/line; broken relative link → link-check/lychee names file + target; `.exceptions/EXC-9999.yaml` (`status: approved`, `expires: "2026-01-01"`) → `check:ledger` fails naming the file and expiry rule; schema byte appended → `check:docs` reports `schema-drift`; unused import in `src/data_ingestor/__init__.py` → `ruff check` reports `F401` + location; fake token in scratch file → gitleaks finding, **not ledger-waivable**. Delete all scratch copies and never leave probe artifacts in the repo.
  - **Acceptance**: every probe produces a non-zero exit naming rule, location, and remediation; no gate silently passes or warns; `git status` afterwards shows only intended feature files.
  - **Depends**: T022
- [x] T024 Placeholder, evidence, budget, and out-of-scope audit (SC-002, SC-007, SC-008, SC-009; quickstart Scenario 11): zero `[PLACEHOLDER:`/`[NEEDS CLARIFICATION:` markers across `AGENTS.md` and all governance files; every local-region fact/command traceable to a repository file or feature contract; composed `AGENTS.md` ≤ 32768 bytes with ≥ 1024 headroom (kit check line); `cat src/data_ingestor/__init__.py` marker-only; no runtime deps/HTTP/storage imports in `src/` or `pyproject.toml`; `git log --oneline main | head -1` = `080467a Initial commit` (history intact); `git status --porcelain .env` empty.
  - **Acceptance**: all greps/scans match expected outcomes; any unresolved fact is escalated with its clause ID instead of being recorded (spec edge case).
  - **Depends**: T022 (parallel with T023/T025 — read-only)
- [x] T025 Publishing identity posture (quickstart Scenario 12; FR-010, SC-009): `test -x scripts/agent-git-setup.sh scripts/gh_token.py`; `.env.example` carries kit placeholders only (`GH_APP_ID`, `GH_INSTALLATION_ID`, `GH_APP_PEM_PATH`, `GH_APP_SLUG`) inside valid managed block markers (`BEGIN datasardines:agent-publishing-identity`); `./.agents/kit/agent-setup.sh check` treats `.env:credentials-missing` as a non-failing notice; `workflows/git/workflow.md` *Agent Publishing Identity* section instructs sourcing the setup before committing/publishing; `.kilo/instructions/agent-git.md` + `.kilo/kilo.jsonc` wire the guidance into agent sessions.
  - **Acceptance**: all Scenario 12 commands match expected outcomes; no real credentials anywhere (SC-009).
  - **Depends**: T022 (parallel with T023/T024 — disjoint probe surface)
- [x] T026 Final compliance audit via `/agents.verify` (bootstrap-procedure Step 10; SC-006): produce the verified/breached/unverifiable report — every US1–US4 acceptance scenario mapped to its passing evidence (T022–T025 outputs); zero breached obligations enforceable by repository files or automation; host protections (rulesets, required checks, tag rules) listed under **unverifiable — pending maintainer action** with the recorded probe facts, waiving nothing and covered by no exception entry; confirm the completion bar of quickstart.md.
  - **Acceptance**: audit document/reply lists verified, breached (expected: none), and unverifiable (expected: host-only items) with evidence per item; no fabricated approvals; D12 posture intact (nothing committed/pushed/PR'd).
  - **Depends**: T023, T024, T025

**Checkpoint**: all quickstart scenarios green; audit separates verified from unverifiable; repository ready for the CTO-gated commit/publish step (bootstrap-procedure Step 11 — out of scope for implementation).

---

## Dependencies & Execution Order

### Phase Dependencies (plan.md Phase Mapping)

- **Phase A** (pin & kit, US1): no dependencies — starts immediately.
- **Phase B** (Python scaffold, US2): no dependencies — starts in parallel with A.
- **Phase C** (docs toolchain, US2): file creation independent of A/B/D; *full verification* of its outputs needs Phase A (`AGENTS.md`), Phase B (ruff config for `.github/scripts/`), and Phase D (seven-file Markdown set) — final proof is in Phase F. Starts in parallel with A/B.
- **Phase D** (governance artifacts, US1/US3/US4): depends on **A** (bundle + pinned repo for vendoring and provenance).
- **Phase E** (workflows, US2): depends on **B, C, D** (file lists and commands must exist).
- **Phase F** (verification, all): depends on **A–E**; runs last across everything.

Governance chain: **A → D → E → F**; B and C run independently of A and join at E.

### File-Ownership Map (parallel groups never touch the same file)

| Group | Exclusive files |
|---|---|
| A | `AGENTS.md`, `.agents/**`, `.kilo/commands/agents.*.md`, `scripts/agent-git-setup.sh`, `scripts/gh_token.py`, `.env.example`, `agents-addendum.md` (draft) |
| B | `pyproject.toml`, `.python-version`, `src/**`, `tests/**`, `uv.lock` |
| C | `package.json`, `package-lock.json`, `.markdownlint.json`, `requirements-ci.txt`, `.github/scripts/**` |
| D | `workflows/git/workflow.md`, `.github/schemas/**`, `specs/001-agent-operating-guidelines/**`, `.exceptions/**`, `.specify/memory/constitution.md`, `agents-addendum.md` (finalize), `README.md`, `.github/CODEOWNERS`, `.github/branch-protection.md`, `.kilo/instructions/**`, `.kilo/kilo.jsonc` |
| E | `.github/workflows/**` |
| F | none (read-only + `/tmp` scratch) |

Cross-group handoffs are safe by construction: A → D (addendum draft → finalize), B/C → E (commands/file lists), D → E (required-check names via the record), all → F (proof).

### Within Each Phase

- A: T001 → T002 → T003 → T004; T005 parallel with T003/T004 (after T002).
- B: T006 ∥ T007 → T008.
- C: T009 ∥ T010 → T011.
- D: T012–T017 all parallel (disjoint files); T015 additionally needs Phase A's T005.
- E: T018 ∥ T019 ∥ T020 → T021.
- F: T022 → (T023 ∥ T024 ∥ T025) → T026.

---

## Parallel Example: Startup Wave

```bash
# Wave 1 — three independent groups, disjoint files (after T001/T002 bundle work for A):
Agent A: "Phases A tasks T001–T005: pin & kit init per bootstrap-procedure Steps 2–4"
Agent B: "Phase B tasks T006–T008: Python scaffold per research D3"
Agent C: "Phase C tasks T009–T011: docs toolchain vendoring per research D4/D5"

# Wave 2 — after A completes:
Agent D: "Phase D tasks T012–T017: governance artifacts (bootstrap-procedure Steps 3, 5, 6)"

# Wave 3 — after B + C + D complete:
Agent E: "Phase E tasks T018–T021: three workflows with pinned SHAs"

# Wave 4 — after everything:
Agent F: "Phase F tasks T022–T026: full verification and audit"
```

---

## Implementation Strategy

### MVP First (US1 — the governance prerequisite)

1. Phase A (US1): standard pinned, kit installed, local region evidence-backed, addendum drafted — validated by `./.agents/kit/agent-setup.sh check` (quickstart Scenario 1).
2. Phase D completes US1's artifact set (addendum finalize + vendored links + schema copies).
3. **STOP and VALIDATE**: US1 independent test passes offline in a fresh clone.

### Incremental Delivery

1. A (+D) → US1 verified.
2. B + C + E → US2 verified: local command set reproduces the merge-blocking gates; recurrence scheduled.
3. D (constitution, ledger, records, identity wiring) → US3 verified.
4. D (README rewrite) → US4 verified.
5. F → end-to-end proof, failure-mode evidence, audit separating verified from unverifiable (host protections stay listed for the CTO/maintainer).

### Suggested MVP Scope

**Phase A + Phase D** (User Story 1 complete). US2 is next by priority (P1); US3/US4 (P2) land with D but are only fully provable after E/F.

---

## Open Questions

None — all prior ambiguities were resolved during `/speckit.plan` clarifications and recorded in [research.md](research.md) (D1–D12) and the spec Clarifications. Implementation-time re-verifications (not open questions, already encoded as task steps): re-confirm the `../agents` pin target (T001) and re-verify sibling action pins/SHAs before mirroring (Phase E preamble).

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks.
- [Story] labels map tasks to spec.md user stories for traceability; Phase F is the cross-story verification phase (no label, per template convention for the final phase).
- Every task's Acceptance line is the proof an implementation subagent must show; commands come from [quickstart.md](quickstart.md) Scenarios 1–12 and [contracts/gates.md](contracts/gates.md).
- Constrained-field rule: every constrained field in [data-model.md](data-model.md) (Entities 1–10) is cited by its owning task above (T002/T003: Entity 1–3; T005/T015: Entity 4; T013: Entity 6; T012: Entities 7/8/10; T014: Entity 5; T016: Entity 12 boundary summary; T017: Entity 9).
- Do NOT commit, push, or open PRs — CTO approval gate (research D12). Do NOT apply host protections — recorded only (T017, bootstrap-procedure Step 9).
- Stop at any checkpoint to validate the phase independently before proceeding.
