# Quickstart: Validating the Ingestor Workflow Bootstrap

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Date**: 2026-12-27

Runnable validation scenarios proving the bootstrap end-to-end. Commands run from the repository root on a clean checkout (fresh clone or the implementation working tree after verification). Prerequisites: Python 3.14 + `uv`, Python 3.12+ on `PATH` as `python3`, Node.js 20 + npm, git. The mock datasource (`data-producer`) and sibling repositories are **not** required — every scenario below works offline from committed files alone (FR-003, edge case). Full gate semantics: [contracts/gates.md](contracts/gates.md). Artifact meanings: [data-model.md](data-model.md).

## Scenario 1 — Offline standards compliance on a fresh clone (US1, SC-001)

```bash
./.agents/kit/agent-setup.sh check
```

**Expected**: exit 0; one success line of the form `AGENTS.md OK: standard v1.2.0, <N> bytes, <M> bytes headroom` with `M ≥ 1024`. No network access, no sibling checkouts.

## Scenario 2 — Root guide carries the standard with zero placeholders (US1, US4, SC-002)

```bash
grep -c 'BEGIN datasardines:standard v1.2.0' AGENTS.md          # expect 1
grep -nE '\[PLACEHOLDER:|\[NEEDS CLARIFICATION:' AGENTS.md      # expect no output (exit 1)
head -1 AGENTS.md                                               # expect '# data-ingestor Agent Guide'
grep -n 'data-producer' AGENTS.md                               # product purpose + first source cited
npm run check:docs                                              # structure + clause + schema-copy check
```

**Expected**: exactly one managed block; zero placeholder/clarification markers; `check-docs.py` passes for `AGENTS.md` and `workflows/git/workflow.md` and reports identical schema copies.

## Scenario 3 — Re-initialization is byte-identical and local content survives (US1, edge case)

Re-run Step 2 of [contracts/bootstrap-procedure.md](contracts/bootstrap-procedure.md) from the same bundle into a scratch clone of this repository, then:

```bash
diff <your-scratch-clone>/AGENTS.md AGENTS.md            # expect identical
diff -r <your-scratch-clone>/.agents .agents             # expect identical
```

**Expected**: all managed files byte-identical; local content outside the markers unchanged; no local content lost.

## Scenario 4 — Tamper detection names file, rule, and remediation (US1)

In a scratch copy:

```bash
printf 'tampered\n' >> AGENTS.md   # or delete .agents/kit/manifest.json, or edit .agents/standard.json
./.agents/kit/agent-setup.sh check; echo "exit=$?"
```

**Expected**: exit 1 with an actionable finding in the `<file>:<rule>:<fix>` form (e.g. `AGENTS.md:block-hash-mismatch` or `kit-file-missing`). Discard the scratch copy.

## Scenario 5 — Documentation gates (US2)

```bash
npm ci
npm run lint:docs
npm run check:docs
npm run check:ledger
npm run check:standards
```

**Expected**: all exit 0. `check:ledger` prints `.exceptions: no exception entries; schema validation skipped` (empty ledger is the correct initial state) and the expiry check passes. The `gitleaks`/`lychee` prerequisites are **not** needed for these.

## Scenario 6 — Offline link check (US2; documents the local lychee gap)

Local machine: `lychee` is **not installed**; the merge-blocking enforcement point is the CI `link-check` job (pinned `lychee-action`, `--no-progress --offline` over the seven-file Markdown set). Offline expectation: relative links and in-page fragments must resolve inside the repository; remote URLs (canonical blob URLs in the managed block, cross-repo data-producer references) are skipped offline — a fresh clone passes without network.

If lychee is available locally:

```bash
lychee --offline --no-progress AGENTS.md README.md agents-addendum.md .github/branch-protection.md workflows/git/workflow.md .exceptions/README.md .kilo/instructions/agent-git.md
```

**Expected**: exit 0, no local-link failures.

## Scenario 7 — Python quality gates on the minimal scaffold (US2)

```bash
uv sync --locked
uv run ruff format --check .
uv run ruff check .
uv run ty check src tests
uv export --format requirements-txt --no-emit-project --output-file /tmp/req.txt && uv run pip-audit -r /tmp/req.txt
uv run bandit -c pyproject.toml -r src -ll
uv run pytest
```

**Expected**: all exit 0. `pytest` runs `tests/unit/test_package.py` (package smoke test). These commands must match `.github/workflows/quality.yml` step-for-step (AUTO-06).

## Scenario 8 — Secret scanning (US2, SC-004; optional locally)

`gitleaks` is CI-enforced in two jobs (`quality.yml: secrets`, `security.yml: secret-scan`) with a weekly schedule. Local equivalent when gitleaks is on `PATH` or via the pinned container:

```bash
gitleaks detect --source . --redact --verbose        # expect exit 0, no findings
git check-ignore .env && echo ".env ignored"         # FR-010 posture (only if a local .env exists; absence is also fine)
```

**Expected**: no findings; `.env` never tracked (kit check reports `.env:credentials-missing` as a **non-failing** notice).

## Scenario 9 — Failure modes produce actionable findings (US2, AUTO-04)

Run each probe in a scratch copy and revert after observing:

| Probe | Command | Expected |
|---|---|---|
| Markdownlint violation | append a trailing-hard-tab line to `README.md`, `npm run lint:docs` | non-zero; finding names rule (e.g. MD…) + file/line |
| Broken relative link | add `[x](./no-such-file.md)` to `agents-addendum.md`, run local lychee or observe CI `link-check` | non-zero naming file + target |
| Ledger expiry rule | commit `.exceptions/EXC-9999.yaml` with `status: approved`, `expires: "2026-01-01"`, run `npm run check:ledger` | non-zero; "approved exception expired on 2026-01-01; gate blocks again" naming the file |
| Schema drift | append a byte to `.github/schemas/exception-ledger.schema.json`, `npm run check:docs` | `schema-drift` finding telling you to re-copy |
| Python gate failure | introduce an unused import in `src/data_ingestor/__init__.py`, `uv run ruff check .` | non-zero; `F401` + location |
| Secret detection | add `ghp_fakeToken1234567890abcdefghijklmnop` to a scratch file, run gitleaks | non-zero finding; **not waivable via the ledger** |

**Expected in every row**: the finding names the rule, location, and a remediation hint; no gate silently passes or warns.

## Scenario 10 — Workflow/record consistency and recurrence (US2, US3, SC-003, SC-004)

```bash
grep -n "continue-on-error" .github/workflows/*.yml        # expect no output
grep -n -A1 "^permissions:" .github/workflows/*.yml          # expect 3 hits, each with `contents: read`
grep -n "schedule:" -A1 .github/workflows/quality.yml .github/workflows/security.yml  # weekly cron present
grep -cE "^\| \`.github/workflows/" .github/branch-protection.md   # expect ≥ 10 check-name rows
grep -nE "markdown-lint|link-check|structure-and-clause-check|exception-ledger|standards-check|gates|secrets|secret-scan|component-analysis|static-security" .github/branch-protection.md
```

**Expected**: the ten required check names in `.github/branch-protection.md` match the job names emitted by the three workflow files exactly; every action ref is a full-length SHA (`@<40+ hex>`), never a tag; host enablement is marked **unverified pending maintainer action** with the read-only probe facts recorded (rulesets `[]`, classic protection 404, public repository).

## Scenario 11 — Out-of-scope guard (US4, SC-007, SC-008)

```bash
cat src/data_ingestor/__init__.py         # expect package marker only — no ingestion, storage, HTTP client code
grep -rnE "requests|httpx|aiohttp|sqlite|postgres|boto3|azure" src/ pyproject.toml | grep -v '^pyproject.toml:1[0-9]' || true   # expect no runtime deps/hits
grep -nE "data-producer|mock datasource|SolisCloud" README.md    # purpose + first source documented
git log --oneline main | head -1                  # expect '080467a Initial commit' — history intact
git status --porcelain .env                       # expect empty (absent/untracked)
```

**Expected**: reader can identify product purpose, multi-source direction, first mock source, and how to reach its documented contract from `README.md` + `AGENTS.md` alone; no ingestion implementation, storage, or production data source exists.

## Scenario 12 — Publishing identity posture (US3)

```bash
test -x scripts/agent-git-setup.sh && echo executable
grep -n "GH_APP_ID\|GH_INSTALLATION_ID\|GH_APP_PEM_PATH\|GH_APP_SLUG" .env.example
grep -rn "BEGIN datasardines:agent-publishing-identity" .env.example   # managed block present
./.agents/kit/agent-setup.sh check    # credentials-missing notice is non-failing
```

**Expected**: placeholder values only (no real credentials, SC-009); the workflow guide's *Agent Publishing Identity* section documents sourcing the setup before committing/publishing; `.kilo/instructions/agent-git.md` + `.kilo/kilo.jsonc` wire the guidance into agent sessions.

## Completion bar

All scenarios pass with the expected outcomes ⇒ US1–US4 acceptance scenarios are locally verified; remaining items (live host protections) are recorded as unverifiable pending maintainer action in `.github/branch-protection.md` (SC-006). Gate command source of truth: [contracts/gates.md](contracts/gates.md).
