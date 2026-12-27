# /agents.init

| Field | Value |
|-------|-------|
| Name | `agents.init` |
| Description | Fill root `AGENTS.md` template placeholders from repository evidence. |
| Audience | Human maintainers and coding agents. |
| Owner | Platform Engineering. |
| Status | active |
| Version | 1.2.0 |
| Invocation | `/agents.init` |

## Scope

This prompt completes the local scaffold in the repository root `AGENTS.md` after the standards kit initialized it. It edits only local content outside the managed markers. It never edits lines inside `<!-- BEGIN datasardines:standard ... -->` through `<!-- END datasardines:standard -->`, the marker lines themselves, or `.agents/standard.json`.

## Required Inputs

Read root `AGENTS.md`, `.agents/standard.json`, and verifiable repository evidence:

- `README.md` or other repository documentation for the product summary.
- Package or build manifests such as `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile`, or `requirements.txt` for the stack and defined commands.
- CI workflow files under `.github/workflows/` for documented build, lint, type-check, and test commands.
- Repository directory layout and existing documentation for named paths.
- `scripts/agent-git-setup.sh`, `scripts/gh_token.py`, and `.env.example` for the publishing identity tooling and required `GH_*` keys.
- Presence of an untracked `.env` (check filename existence only; never open, read, or print it).

## Steps

1. Inspect the evidence files and list every `[PLACEHOLDER: ...]` in the local region of root `AGENTS.md`.
2. Replace each placeholder with a concise value backed by cited repository evidence. Name the evidence file in your working notes or summary.
3. For build, lint, type-check, and test commands, record only commands defined in repository manifests, CI configuration, or documented tooling files. Never fabricate commands, versions, paths, or product facts, and never claim to have run a step you did not run.
4. Verify the publishing identity tooling and credentials: confirm `scripts/agent-git-setup.sh`, `scripts/gh_token.py`, and `.env.example` exist and that `.env.example` documents `GH_APP_ID`, `GH_INSTALLATION_ID`, `GH_APP_PEM_PATH`, and `GH_APP_SLUG`. Report missing items with the recovery instruction to re-run kit init from a release bundle or tagged canonical checkout (running upgrade first when the pin is older) and following `kit/README.md`; upgrade alone does not install kit files. Check for an untracked `.env` by filename existence only; when it is absent, report how to obtain credentials by copying `.env.example` to `.env` and filling the four `GH_*` variables. Never read secret values, never print or echo secret values, and never commit secret values; never publish with the human `gh` identity and never fall back to the human account.
5. When evidence does not establish a value, replace the placeholder with an explicit `[NEEDS CLARIFICATION: <specific question>]` marker instead of guessing.
6. Leave every byte inside the managed block markers, the marker lines, and `.agents/standard.json` unchanged. Preserve all other local text outside the placeholders.
7. Report a completion summary with each resolved field, its evidence path, every unresolved `[NEEDS CLARIFICATION: ...]` item raised to the human, and any missing publishing identity tooling or credential items with their recovery instructions.

## Rules

- Use repository evidence only.
- Do not invent or assume commands, versions, or facts not found in the repository.
- Do not edit the managed block, marker lines, or pin file.
- Do not skip or weaken required checks; use `.agents/kit/agent-setup.sh check` for deterministic verification.
- Never read secret values, never print or echo secret values, and never commit secret values.
- Never publish with the human `gh` identity; report missing publishing identity tooling or credentials instead of falling back to the human account.
- Use synthetic placeholder values in any example.

## Completion Signal

No `[PLACEHOLDER: ...]` remains in root `AGENTS.md`; each replacement is either backed by repository evidence or is an explicit `[NEEDS CLARIFICATION: ...]` item listed for the human; missing publishing identity tooling and credentials are reported with recovery instructions; the managed block hash matches `.agents/standard.json`.
