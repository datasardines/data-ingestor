# Git Host Protection Baseline for the Default Branch

## Purpose and Authority

This record states the Git host protections that make the version-control standard mechanical rather than advisory. It implements the `VCS` clauses in [AGENTS.md](../AGENTS.md) with the operational steps in [workflows/git/workflow.md](../workflows/git/workflow.md), and it is the reviewable, versioned source for what a maintainer must apply on the host. Where this record and `AGENTS.md` differ, `AGENTS.md` prevails and the mismatch is corrected in the same change. Deviations go through the exception ledger in [`.exceptions/`](../.exceptions/README.md); they are never granted silently.

## Verification Status

| Field | Value |
|-------|-------|
| Host | GitHub (`datasardines/data-ingestor`) |
| Mechanism | Repository rulesets (primary); classic branch protection (fallback) |
| Record path | `.github/branch-protection.md` |
| Last verified | 2026-12-27 |

`Last verified` records a repository-file review only, and repository-file verification is deliberately distinguished from live-host verification:

- **Verified (repository files)**: this record exists and matches the gate contract; the required check names below equal the exact job names emitted by the workflow files; the trigger statements match the workflow `on:` blocks; the Markdown lint, offline link check, structure/clause check, ledger check, and standards kit check pass on the reviewed tree.
- **Not verified (live host)**: no ruleset, classic branch protection, required-check list, merge-method restriction, signature requirement, or tag rule is applied on the GitHub host today. Host enablement is **unverified pending maintainer action**: a maintainer must apply the settings, run the verification matrix below on a scratch repository or the live host, and update `Last verified` only after those checks pass (VCS-18, VCS-22). The read-only API probe under Rollout and Known Limitations is a remediation input, never verification that protections are applied.

## Required Status Checks

The exact GitHub check names produced by the required workflows:

| Workflow | Required check |
|----------|----------------|
| `.github/workflows/docs-quality.yml` | `markdown-lint` |
| `.github/workflows/docs-quality.yml` | `link-check` |
| `.github/workflows/docs-quality.yml` | `structure-and-clause-check` |
| `.github/workflows/docs-quality.yml` | `exception-ledger` |
| `.github/workflows/docs-quality.yml` | `standards-check` |
| `.github/workflows/quality.yml` | `gates` |
| `.github/workflows/quality.yml` | `secrets` |
| `.github/workflows/security.yml` | `secret-scan` |
| `.github/workflows/security.yml` | `component-analysis` |
| `.github/workflows/security.yml` | `static-security` |

Trigger and merge-group consistency statement: all three required-check workflows trigger on `pull_request`, `push` to `main`, and `merge_group`; `.github/workflows/quality.yml` and `.github/workflows/security.yml` also run a weekly `schedule` (`cron: "0 3 * * 1"`) so security verification recurs without a proposed change. The workflow files are introduced by this same reviewed change, and the check names are fixed by the gate contract and the workflow job names; they must not drift from this record.

- A skipped, cancelled, missing, or unavailable required check blocks merge and never passes (AUTO-05, AUTO-08, VCS-07, VCS-22).
- Renaming, adding, or removing a check requires updating this record in the same change.
- These names are asserted from the repository files in this change; host-side enablement of the required-check list remains unverified as stated above.

## Default Branch Ruleset

Target: `~DEFAULT_BRANCH` (`main` by convention).

| Rule | Setting | Requirement |
|------|---------|-------------|
| Restrict deletions | Enabled | Only the named break-glass bypass can delete the default branch; routine bypass prohibited |
| Block force pushes | Enabled (`non_fast_forward` blocked) | Force push and history rewrite on trunk forbidden (VCS-05, VCS-10) |
| Require linear history | Enabled | Merge commits rejected; squash merge is the only allowed method (VCS-08) |
| Require a pull request before merging | Enabled | Direct pushes to trunk blocked (VCS-05) |
| Required approvals | At least 1 | Independent reviewer; the author or the same agent identity never satisfies it (VCS-06, VCS-17) |
| Dismiss stale pull request approvals | Enabled | A new push invalidates prior approval |
| Require review from code owners | Enabled | `.github/CODEOWNERS` governs workflow, policy, standard, exception, guide, and agent-script files (VCS-06) |
| Require approval of the most recent reviewable push | Enabled | The last pusher cannot rely on an approval that predates their push |
| Require conversation resolution | Enabled | All review threads resolved before merge |
| Allowed merge methods | `squash` only | Merge commit and rebase merge disabled in repository settings (VCS-08) |
| Automatically delete head branches | Enabled (repository setting) | Change branch deleted after merge (VCS-04, VCS-08) |
| Require status checks to pass | Enabled, strict | The ten checks in Required Status Checks; skipped, cancelled, missing, or unavailable blocks (VCS-07, VCS-22) |
| Require branches to be up to date / merge queue | Strict up-to-date until a merge queue is enabled | See Merge Queue |
| Require signed commits | Not enforced | Signing is not provisioned; decision recorded under Metadata and Signing |
| Restrict updates | Not enabled initially | If enabled later, first verify pull request merges, merge queue behavior, and automation still work |
| Restrict creations | Not applicable to the existing default branch | Tag creation restrictions apply under Tags and Releases if release tags are introduced |

Classic fallback mapping where rulesets are unavailable: branch protection on `main` with "Require a pull request before merging" (1 approval), "Dismiss stale pull request approvals when new commits are pushed", "Require review from Code Owners", "Require approval of the most recent reviewable push", "Require conversation resolution before merging", "Require status checks to pass" with the ten names above, "Require branches to be up to date before merging", "Require linear history", "Do not allow force pushes", "Do not allow deletions", and no administrator bypass. Do not remove existing classic protection while introducing rulesets; verify aggregate rules after rollout.

## Merge Queue

- **Decision**: strict required-check up-to-date fallback is the recorded decision for now. Activate the merge queue only when the plan supports it and every required-check workflow triggers on `merge_group`; all three workflow files already include that trigger.
- **Active mode** (when available): repository-level merge queue with merge method `SQUASH`; required checks report on `merge_group` before any queued entry merges.
- **Fallback mode** (current): "Require branches to be up to date before merging" with strict status checks, plus serialized merges discipline from the workflow guide.
- **Prerequisites and limitations**: the queue rule is repository-level only, cannot combine with classic wildcard branch patterns or conflicting organization-level queue rules, and changing modes never relaxes review, checks, linear history, or deletion protections.

## Tags and Releases

Recorded decision: **no versioned release process currently exists in this repository.** No release tags are created, no release workflow exists, and consequently no tag ruleset is applied on the host today. That absence is a recorded decision, not a verified host control.

If a versioned release process is introduced, before the first release tag is created:

| Rule | Requirement |
|------|-------------|
| Target pattern | `refs/tags/v*` (or the documented repository release pattern) |
| Restrict creations | Only an authorized maintainer or release-automation identity can create matching tags |
| Restrict updates | Only the authorized identity can move a matching tag; force updates blocked |
| Restrict deletions | Only the authorized identity can delete a matching tag |
| Release integrity | Every release tag points to a trunk commit that passed all required quality and security gates (VCS-13); releases never build from a non-trunk or non-gate-passing commit |

## Metadata and Signing

- Where the plan and organization support metadata restrictions, configure them on the default-branch ruleset in evaluate or report-only mode first:
  - Branch names matching `^(feat|fix|docs|chore|refactor|perf|test|build|ci|revert)/[a-z0-9._-]+$` (VCS-03).
  - Squash commit subjects matching `^(feat|fix|docs|chore|refactor|perf|test|build|ci|revert)(\([a-z0-9._/-]+\))?!?: .+$` (VCS-10); with squash merges, validation applies to the resulting squash commit.
- Metadata rules apply forward only to new pushes; they never rewrite existing history and they are not a substitute for review, required checks, or branch protection. Committer-email restrictions must allow the host noreply identity required by squash merge.
- Signing decision: commit signing is not provisioned for every contributor and agent in this repository, so required signatures are not enforced yet. This is a recorded decision under Platform Engineering review, not an approved exception. If a maintainer requires signature enforcement before provisioning completes, a time-bound exception entry must be proposed under [`.exceptions/`](../.exceptions/README.md) and approved by the Platform Engineering maintainers; the implementing agent never self-approves, and no such approved exception exists today.
- Where signing is provisioned on another repository, the ruleset there enables `required_signatures`; contributors and agents sign commits before push, because unsigned pull request heads can block squash merge.

## Automation Controls

- `GITHUB_TOKEN` defaults to read-only repository contents (`contents: read`); each job requests only the minimum permission it needs, and quality gates request no cloud credentials or secrets.
- Third-party actions and reusable workflows are pinned to full-length commit SHAs from the official repository; container images are pinned by immutable digest; tool versions are pinned in `package.json`, `package-lock.json`, and `requirements-ci.txt`.
- Untrusted pull request code is never checked out and executed with secrets or write tokens in a privileged `pull_request_target` or `workflow_run` context; no workflow in this repository uses `pull_request_target`.
- Code-owner review is required, where ownership exists, for the paths listed in `.github/CODEOWNERS`: `.github/workflows/**`, `.github/branch-protection.md`, `.github/CODEOWNERS`, `.github/scripts/**`, `.github/schemas/**`, `AGENTS.md`, `agents-addendum.md`, `.agents/**`, `.exceptions/**`, `workflows/**`, `scripts/**`, `package.json`, `package-lock.json`, `requirements-ci.txt`, `.kilo/**`, and `specs/001-agent-operating-guidelines/**`. `.github/CODEOWNERS` records the actual maintainer owner `@bendlikeabamboo` because the `datasardines` organization has no Platform Engineering team handle on the host (verified 2026-12-27).

## Bypass and Break-Glass

- Routine contributors, agents, and administrators have no standing bypass on trunk or release tags.
- If break-glass is unavoidable, the bypass is a named, auditable Platform Engineering maintainers group recorded here, exercised only under an approved exception in [`.exceptions/`](../.exceptions/README.md) with a finite expiry and a remediation plan, followed by a verification check and restoration of normal protections.
- Every bypass use is logged in the review or the exception record; silently weakening, disabling, or skipping a protection is prohibited (ENF-09, VCS-24).
- After any break-glass event, verify the protection is restored and the exception record is visible in version control.

## Rollout and Known Limitations

- Do not remove existing classic branch protection while introducing rulesets; both layers apply together and the most restrictive rule wins. Verify the aggregate rules after rollout.
- Introduce new rulesets in evaluate mode where the host offers it; otherwise validate on a scratch repository first.
- Read-only host probe on 2026-12-27 (public repository): `gh api repos/datasardines/data-ingestor/rulesets` returns `[]` (no rulesets configured); classic branch protection on `main` returns HTTP 404 ("Branch not protected"); the repository is public, so rulesets are plan-available but simply unapplied; repository settings report `allow_merge_commit: true`, `allow_rebase_merge: true`, `allow_squash_merge: true`, and `delete_branch_on_merge: false`; `gh api orgs/datasardines/teams` returns no teams, so `.github/CODEOWNERS` names the maintainer account `@bendlikeabamboo`. These are current observed facts and remediation inputs for maintainer action, not applied protections, and no exception entries are created for them — host gaps waive nothing.
- Live-host enablement of every row above remains unverified until a maintainer applies the settings and runs the verification matrix; the repository-file verification recorded here does not transfer to the host.
- A control that cannot be enabled is recorded here with its classic fallback, and if it gates a blocked change, an approved time-bound exception is required rather than a silent skip.

## Verification Matrix

Run this matrix in a sandbox or scratch repository with the baseline applied. Destructive checks (force push, deletion, tag manipulation, bypass attempts) run only there — never against live trunk, a real tag, or a shared branch.

| Forbidden action | Expected result |
|------------------|-----------------|
| Direct push to the default branch | Rejected by required pull request / update restriction |
| Force push to the default branch | Rejected by non-fast-forward block |
| Delete the default branch | Rejected by deletion restriction |
| Merge a pull request without any approval | Blocked by required approvals |
| Author (or the same agent identity) approves their own pull request | Approval does not satisfy the independent-approval requirement; merge stays blocked |
| Push a new commit after approval | Prior approval dismissed; merge blocked until the most recent reviewable push is approved |
| Merge with an unresolved review conversation | Blocked by required conversation resolution |
| Merge with a failing required check | Blocked |
| Merge with a skipped, cancelled, missing, or unavailable required check | Blocked |
| Merge using a merge commit or rebase merge | Blocked by linear history / squash-only merge method |
| Change a workflow, policy, standard, exception, guide, or agent-script file without code-owner review | Merge blocked by required code-owner review |
| Create, force-update, or delete a release tag without authorization | Rejected by the tag ruleset once release tags exist; no release tags are created today (recorded decision) |
| Produce a release artifact from a non-trunk or non-gate-passing commit | Prevented: no release process exists (recorded decision) |
| Valid pull request through the required flow | Allowed; squash merge yields one linear trunk commit; head branch auto-deleted |

`Last verified` is updated only after a maintainer executes the matrix live and records the outcome in this file.
