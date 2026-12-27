# Exception Ledger

This directory is the single place to record a time-bounded, approved deviation from a clause or gate in [AGENTS.md](../AGENTS.md).

## Convention

- One YAML document per exception, named `EXC-<NNNN>.yaml`.
- Each entry is validated against the [exception ledger schema](../.github/schemas/exception-ledger.schema.json) by the `exception-ledger` job in `.github/workflows/docs-quality.yml`.
- The approving authority is the Platform Engineering maintainers. `approved_by` must name that authority; no entry is self-approved.
- Every entry carries a finite `expires` date and a concrete `remediation_plan`. There is no open-ended waiver.
- Dates are quoted strings (`"YYYY-MM-DD"`) so the entry remains valid against the JSON Schema.
- Gates read the ledger to decide waiver status. An approved entry past `expires`, or an entry with `status: revoked`, waives nothing and the gate blocks again.
- Secret findings are never waivable; a detected secret is disclosed through the security process and remediated, not waived (SEC-07).
- The ledger starts with zero entries; the directory holds only this `README.md` until a reviewed change adds an entry.
- Entries are visible in version control and are audited in review.

## Fields

| Field | Meaning |
|-------|---------|
| `id` | Unique identifier, `EXC-<NNNN>`. |
| `clause_id` | The waived clause (`MAINT`, `AUTO`, `SEC`, `PERF`, `DOCS`, `VCS`, `ENF`) or `gate:<name>`. |
| `justification` | Why the deviation is necessary; the schema requires at least 20 characters. |
| `requested_by` | Contributor requesting the exception. |
| `approved_by` | Approving authority; must be the Platform Engineering maintainers. |
| `created` | ISO-8601 date the entry was opened. |
| `expires` | ISO-8601 finite expiry date, strictly after `created`. |
| `remediation_plan` | Concrete path to removing the deviation; the schema requires at least 20 characters. |
| `status` | One of `proposed`, `approved`, `expired`, `revoked`. |

## Validation

Run from the repository root:

```bash
npm ci
npm run check:ledger
```

`npm run check:ledger` schema-validates every `.exceptions/*.yaml` and `.exceptions/*.yml` entry against the schema when any entry exists, then blocks any approved entry past `expires`. With no entries it reports the empty-ledger state. The equivalent direct commands are:

```bash
npx --no-install ajv-cli validate --spec=draft2020 --strict=false -s .github/schemas/exception-ledger.schema.json -c ajv-formats -d ".exceptions/*.yaml" -d ".exceptions/*.yml"
python3 .github/scripts/check-ledger.py
```

## Schema Provenance

The schema is vendored from the canonical `datasardines/agents` standard release `v1.2.0`, source path `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json`, commit `1115e1b3f8abb9451a33acec6a60ba0b851251af339eecf74f0f0d10cd32600a`. Local copies live at `.github/schemas/exception-ledger.schema.json` (used by validation) and `specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json` (so the workflow guide's relative link resolves); both must stay byte-identical (`check-docs.py` `schema-drift`).

## Example

```yaml
id: EXC-0001
clause_id: AUTO-02
justification: Synthetic example showing a temporary waiver pending a tool migration.
requested_by: example-contributor
approved_by: Platform Engineering maintainers
created: "2026-01-01"
expires: "2026-03-31"
remediation_plan: Replace the waived gate with the conforming tool and re-enable the check.
status: proposed
```
