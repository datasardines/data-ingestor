# data-ingestor Standards Addendum

- Back to standard: [AGENTS.md](AGENTS.md)
- Pinned standard version: 1.2.0
- Status: active

## Scope and Authority

This addendum adds local detail for data-ingestor and points back to [AGENTS.md](AGENTS.md), which carries the Data Sardines Agent Operating Guidelines at version 1.2.0. Per ENF-01, this addendum must not redefine any clause and must not contradict any clause. Where this addendum and the standard disagree, the standard prevails.

## Local Rules

### Quality and documentation gates

Every change MUST pass these gates locally and in CI (AUTO-01). The local command set reproduces the merge-blocking checks exactly (AUTO-06). A failing, skipped, cancelled, or missing required check blocks merge; a skipped required check is treated as a failure (VCS-22).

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

CI runs the same commands in `.github/workflows/docs-quality.yml` and `.github/workflows/quality.yml`. `quality.yml` and `.github/workflows/security.yml` also run the secret, component, and static security scans on a weekly schedule (Monday 03:00 UTC) so security verification continues without a proposed change (SEC-04).

### Deviations

All deviations from a clause or gate MUST use the single exception ledger process under `.exceptions/` described in [`.exceptions/README.md`](.exceptions/README.md) (ENF-04). Every entry MUST name the approving authority (Platform Engineering maintainers), carry a finite expiry, and include a remediation plan; approved entries past expiry or revoked entries waive nothing. A detected secret is removed and handled through the security process (SEC-07); secret findings are never waivable through the ledger.

### Synthetic values

All example values, configuration templates, and committed data MUST be synthetic placeholders or openly licensed demo content (SEC-08); real credentials, client data, and personal data MUST NOT enter the repository.

## Escalation

If a local need conflicts with a clause, stop and escalate to a human maintainer with the clause ID and the conflicting text instead of writing contradictory guidance.
