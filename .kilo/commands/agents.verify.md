# /agents.verify

| Field | Value |
|-------|-------|
| Name | `agents.verify` |
| Description | Read-only compliance audit against the repository pinned standard. |
| Audience | Human maintainers and coding agents. |
| Owner | Platform Engineering. |
| Status | active |
| Version | 1.1.0 |
| Invocation | `/agents.verify` |

## Scope

This prompt performs a read-only audit of the repository against the standard pinned in root `AGENTS.md` and `.agents/standard.json`. By default it reports findings and does not edit files unless the human explicitly requests fixes after the report.

## Required Inputs

Read the pinned standard version and managed clauses from root `AGENTS.md`, `.agents/standard.json`, repository files and CI configuration, and existing exception ledger entries under `.exceptions/`.

## Steps

1. Run `.agents/kit/agent-setup.sh check` first and report any deterministic failures exactly as printed.
2. Read the pinned standard clauses and review repository evidence such as workflows, branch-protection records, scripts, and exception entries against them.
3. Report each finding in the form `<file>:<clause-id>:<evidence>:<remediation>`. Include skipped checks, missing required workflows, direct-trunk practices, and missing exception records where observable.
4. Separate verified conforming items, breached items with clause IDs, and unverifiable items that need human confirmation.
5. Do not edit files by default. If the human explicitly requests fixes after the report, make only the requested reviewed changes and rerun the check.

## Rules

- Read-only by default; report findings without editing files.
- Use repository evidence only; never fabricate checks, paths, or results.
- Use the clause ID or `gate:<name>` with evidence and remediation for every finding.
- Do not skip or weaken required checks; point to `.agents/kit/agent-setup.sh check` and existing repository gates.
- Use synthetic placeholder values in any example and never include secrets or client data.

## Completion Signal

Every finding names a clause ID or `gate:<name>` with evidence and remediation, the report clearly separates verified, breached, and unverifiable items, and no files changed unless the human requested fixes.
