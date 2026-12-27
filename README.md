# data-ingestor

Data Sardines OPC Data Ingestor — multi-source ingestion for the Data Sardines product line. This is the first Data Sardines product, marking the start of Data Sardines work: it will consume telemetry from multiple sources over time, and the first source is the deterministic mock datasource published by [datasardines/data-producer](https://github.com/datasardines/data-producer/blob/main/README.md).

The repository is currently at its bootstrap milestone: governance, quality gates, and a minimal Python 3.14/uv package scaffold (`src/data_ingestor/`) with no ingestion behavior yet. Real ingestion work follows this setup in later features.

## First data source boundary

The first source is a clock-advancing, deterministic simulation of one residential Solis S6-GR1P5K-S-class 5 kW inverter plant, served as a SolisCloud-compatible HTTP API: an anonymous `GET /health` snapshot plus `POST /v1/api/*` business endpoints returning the envelope `{"success": true, "code": "0", "msg": "success", "data": ...}`, cursor-based pagination (`minId`, `pageSize` default 20, maximum 100), and two authentication layers (Functions-host function key plus SolisCloud-style HMAC headers). All identities, serials, coordinates, and telemetry in the source are synthetic (CC0-1.0 scenario content).

The producer contract is referenced, not duplicated here. Authoritative detail lives in the producer repository: [product overview and contract summary](https://github.com/datasardines/data-producer/blob/main/README.md) and [contract notes](https://github.com/datasardines/data-producer/blob/main/specs/002-solis-inverter-producer/contracts/contract-notes.md). The ingestor pins an exact producer ref only when integration work starts; no gate or test in this repository starts, vendors, or probes the datasource, and all setup verification passes with it offline.

## Out of scope

This bootstrap introduces no ingestion pipeline code, HTTP client, scheduler, queue, or storage engine, and no production data sources. Adding ingestion behavior is future feature work that starts from the boundary above.

## Local gate commands

All commands run from the repository root and reproduce the merge-blocking CI checks (AUTO-06):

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

Install and verify the package locally with `uv sync --locked` followed by `uv run pytest`.

## Governance

- Operating standard and agent rules: [AGENTS.md](AGENTS.md), standard v1.2.0 pinned in `.agents/standard.json`.
- Repository addendum (local detail citing clause IDs): [agents-addendum.md](agents-addendum.md).
- Trunk-based workflow for humans and agents: [workflows/git/workflow.md](workflows/git/workflow.md).
- Exception process: [.exceptions/README.md](.exceptions/README.md).
- Branch protection record: [.github/branch-protection.md](.github/branch-protection.md).
- Product principles: [.specify/memory/constitution.md](.specify/memory/constitution.md).

Synthetic-data rule: every committed example value, fixture, and configuration template uses synthetic placeholders or openly licensed demo content; real credentials and client-identifying data never enter the repository (SEC-08).
