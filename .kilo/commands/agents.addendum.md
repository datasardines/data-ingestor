# /agents.addendum

| Field | Value |
|-------|-------|
| Name | `agents.addendum` |
| Description | Draft or update a repository addendum that complies with ENF-01. |
| Audience | Human maintainers and coding agents. |
| Owner | Platform Engineering. |
| Status | active |
| Version | 1.1.0 |
| Invocation | `/agents.addendum` |

## Scope

This prompt creates or updates the optional repository addendum file `agents-addendum.md`. It enforces ENF-01: the addendum must link back to `AGENTS.md`, name the pinned standard version, cite clause IDs where local detail narrows a rule, and must not redefine or contradict any clause. It edits only `agents-addendum.md` and, on first creation, the local pointer in root `AGENTS.md` outside the managed markers. It never edits lines inside the managed block markers or `.agents/standard.json`.

## Required Inputs

Read root `AGENTS.md`, the pinned version from `.agents/standard.json`, existing `agents-addendum.md` if present, and repository evidence:

- `.agents/kit/templates/addendum.md.tmpl` as the starting structure or validation template.
- The pinned standard clauses inside root `AGENTS.md` with their clause IDs such as `VCS-06` or `ENF-01`.
- Local repository rules, CI configuration, and documented constraints supplied by the maintainer.

## Steps

1. Read the pinned standard version and the normative clause text from root `AGENTS.md`.
2. Start from `.agents/kit/templates/addendum.md.tmpl` or validate an existing `agents-addendum.md` against it.
3. Open the addendum with a link to `AGENTS.md` and state the pinned standard version.
4. For each local rule that narrows a standard rule, cite the clause ID (`AREA-NN`) in parentheses or an explicit clause row, then state the stricter local requirement and its reason.
5. Check each proposed rule against the standard. If local guidance conflicts with a clause, stop before writing; quote the clause ID and the conflicting text, explain why it conflicts, and ask the human to resolve it by amending the addendum or proposing an amendment to the standard. Do not write the conflicting text.
6. Write or update only `agents-addendum.md`. When the addendum is first created, add or keep a local pointer to `agents-addendum.md` in root `AGENTS.md` outside the managed markers; never touch the markers or the pin.
7. Report the final addendum path, cited clause IDs, and the unchanged managed block hash.

## Rules

- The addendum must reference the standard through `AGENTS.md` and state the pinned standard version.
- Cite a clause ID for every local rule that narrows a standard rule.
- The addendum must not redefine any clause and must not contradict any clause.
- Stop and escalate to the human on any conflict instead of writing contradicting guidance.
- Use synthetic placeholder values in examples and never include secrets or client data.
- Do not skip or weaken required checks; use `.agents/kit/agent-setup.sh check` for deterministic verification.

## Completion Signal

`agents-addendum.md` links to `AGENTS.md`, states the pinned standard version, cites clause IDs for narrowed rules, contains no contradiction or redefinition, and the root `AGENTS.md` managed block hash and pin are unchanged.
