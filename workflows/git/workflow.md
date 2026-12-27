# Git Workflow

| Field | Value |
|-------|-------|
| Name | Git Workflow |
| Description | Operational trunk-based workflow for human developers and AI agents. |
| Scope | All Data Sardines repositories governed by AGENTS.md. |
| Audience | Human developers; AI coding agents. |
| Owner | Platform Engineering |
| Status | active |
| Version | 1.2.0 |
| Last amended | 2026-12-25 |
| Normative source | [AGENTS.md](../../AGENTS.md) |

This is a living guide. It is active, reviewed on change, and amended in place with the standard it accompanies.

## Source of Truth and Scope

[AGENTS.md](../../AGENTS.md) is the single normative source for version control. The clauses in its [Version Control Workflow](../../AGENTS.md#version-control-workflow) section (area `VCS`) are authoritative. Where this guide and `AGENTS.md` disagree, `AGENTS.md` prevails and the mismatch is corrected in the same change.

This guide adds procedure, copy-paste commands, decision points, and completion signals so a human or an AI agent can execute the workflow without private context. It defines no obligation of its own; every rule below traces to a `VCS` clause.

## Prerequisites

- Git 2.30 or later with a configured identity visible in commit metadata.
- Access to the repository remote and, for review steps, GitHub permissions to open and review pull requests.
- GitHub CLI (`gh`) authenticated for host actions (`gh auth status`), or a minted `GH_TOKEN` from [Agent Publishing Identity](#agent-publishing-identity).
- Node.js with `npm ci` completed at the repository root, and Python 3.12 for the documentation gates.
- A Markdown linter and link checker matching the repository workflows, or the repository's documented local equivalents.
- For agents: one task per branch and one Git worktree per task, no standing approval or merge permission, `uv`, and the GitHub App variables in [`.env.example`](../../.env.example).

All commands run from the governed repository root unless a command states another working directory.

## Quick Start

1. [Start from Current Trunk](#start-from-current-trunk) — fetch and fast-forward `main`.
2. [Create a Short-Lived Change Branch](#create-a-short-lived-change-branch) — one branch, one logical change.
3. [Make Commits and Keep the Branch Current](#make-commits-and-keep-the-branch-current) — atomic commits and rebase onto `main`.
4. [Run Local Checks and Open a Pull Request](#run-local-checks-and-open-a-pull-request) — run the same gates as the host.
5. [Review, Merge Queue, and Merge](#review-merge-queue-and-merge) — independent approval, required checks, squash merge.
6. [Verify and Clean Up](#verify-and-clean-up) — confirm the merge and delete the branch and worktree.

## Branch and Commit Model

- **Trunk**: `main` is the only durable integration branch and the only merge target (VCS-01).
- **Change branch**: cut from current `main`, scoped to one logical change, owned by one developer plus their agents or a pair, and targeted for same-day integration with a two-day maximum. Agent-created branches merge or close within one day (VCS-02).
- **Branch name**: `type/short-description` with lowercase ASCII letters, digits, dots, and hyphens; `type` is `feat`, `fix`, `docs`, `chore`, `refactor`, `perf`, `test`, `build`, `ci`, or `revert` (VCS-03).
- **Commit style**: Conventional Commits, with intent and enough context for a reviewer who lacks private context (VCS-10).
- **History**: linear trunk history, squash merge only, merge commits and rebase merge disabled, head branch deleted after merge (VCS-08).
- **Lifetime**: a branch that cannot land within the limit is decomposed, moved behind a default-off flag, converted to branch by abstraction, or covered by a recorded exception (VCS-02, VCS-11, VCS-12).

The optional diagram mirrors the numbered steps below; the text is complete without rendering it.

```mermaid
flowchart LR
    A["Current main"] --> B["Create short-lived branch"]
    B --> C["Commit and rebase onto main"]
    C --> D["Open pull request"]
    D --> E["Review and required checks"]
    E --> F["Squash merge to main"]
    F --> G["Delete branch and verify"]
```

## Start from Current Trunk

Working directory: repository root.

```bash
git fetch origin
git switch main
git pull --ff-only origin main
git status --short --branch
```

Expected result: local `main` is up to date with `origin/main`, `git status` shows a clean tree, and the branch line names `main`. Completion signal: `Your branch is up to date with 'origin/main'`.

## Create a Short-Lived Change Branch

Working directory: repository root, on a clean `main`.

```bash
git switch -c feat/short-description origin/main
```

Replace `short-description` with lowercase letters, digits, dots, or hyphens and choose the `type` prefix from VCS-03. Examples: `fix/stale-link-check`, `docs/workflow-pitfalls`, `test/ledger-expiry`.

Decision point: if the task cannot land within the lifetime limit, stop and follow [Handling Incomplete or Large Work](#handling-incomplete-or-large-work) instead of opening a long-lived branch. Expected result: the new branch points at current `origin/main`. Completion signal: `Switched to a new branch` with the intended name.

## Make Commits and Keep the Branch Current

Working directory: your worktree root.

```bash
git add <paths>
git commit -m "docs(workflow): explain short-lived branch cleanup"
git fetch origin
git rebase origin/main
```

- Make atomic commits that each express one intent; the pull request title and description carry why, risk, verification, and rollback (VCS-10).
- Keep the branch current by rebasing or updating from `main`, then rerun the required checks (VCS-09).
- Force-push only your own unmerged change branch after a rebase: `git push --force-with-lease origin HEAD`. Never force-push `main` or a shared branch (VCS-10).

Decision point: if the rebase exposes a semantic conflict you cannot resolve safely, stop and escalate rather than guessing. Expected result: a linear branch on top of current `origin/main`. Completion signal: rebase reports success and `git log --oneline origin/main..HEAD` lists only your commits.

## Run Local Checks and Open a Pull Request

Working directory: repository root.

```bash
npm ci
pip install pyyaml==6.0.4
npm run lint:docs
lychee --no-progress --offline AGENTS.md workflows/git/workflow.md .github/branch-protection.md
npm run check:docs
npm run check:ledger
git push -u origin HEAD
gh pr create --base main --fill
```

The local commands must match the repository's required checks; never skip, suppress, or locally disable a required check (VCS-07). Write a pull request title in Conventional Commits style and a description stating intent, reason, risk, verification performed, and rollback or why none is needed (VCS-10).

Expected result: every local command exits 0 and the pull request targets `main`. Completion signal: `gh pr create` prints the pull request URL.

## Review, Merge Queue, and Merge

- At least one independent approving review is required; the author and any agent operating under the author identity cannot self-approve (VCS-06, VCS-17).
- Stale approvals are dismissed when new commits are pushed; re-request review after pushing.
- Code-owner review is required where ownership exists; all review conversations must be resolved.
- Every required quality and security check must pass; skipped, missing, or unavailable checks block merge (VCS-07).
- The branch must be up to date with `main` or validated through the merge queue against latest `main` (VCS-09).
- The pull request merges as one squashed commit; the head branch is deleted automatically (VCS-08).

```bash
gh pr checks
gh pr view --json reviewDecision,mergeStateStatus,isDraft
gh pr merge --squash --delete-branch
```

Decision point: if approval is dismissed or a check fails, fix the branch, rerun the checks, and request re-review; see [Recovery and Failure Modes](#recovery-and-failure-modes). Expected result: the pull request is approved, all required checks pass, and squash merge is the only allowed method. Completion signal: the pull request shows merged and the remote head branch is gone.

## Verify and Clean Up

Working directory: repository root.

```bash
git switch main
git fetch origin
git pull --ff-only origin main
git log --merges --oneline -n 5
git branch -d feat/short-description
git worktree remove ../wt-short-description
```

Expected result: `main` contains one linear commit for the change, no merge commits appear from the protected flow, and the local branch and worktree are removed. For agents, delete the abandoned worktree and branch when a task is closed. Completion signal: `git status` is clean, the branch is deleted locally and remotely, and `git worktree list` no longer shows the task worktree.

## Handling Incomplete or Large Work

Use this decision table instead of extending a branch (VCS-02, VCS-11, VCS-12).

| Situation | Decision condition | Action | Completion signal |
|-----------|--------------------|--------|-------------------|
| Multi-step feature | Work cannot land in one small change | Decompose into independently mergeable changes; keep incomplete user-visible behavior behind a flag defaulting off | Each increment merges to `main`; behavior stays off in production |
| Cross-cutting replacement | Change cannot be toggled at runtime | Branch by abstraction: introduce an interface or seam, migrate callers in small integrated steps, remove the old path | Callers migrate in separate merged changes; old path removed |
| Throwaway experiment | Expected to be discarded | Short-lived spike branch, never merged; close and delete it | Spike branch closed and deleted; trunk unchanged |
| Flag lifecycle | Release flag rollout completed or abandoned | Remove the flag and the dead code path in a follow-up change | Flag entry and dead branch deleted; owner confirms |

Feature flag rules:

- Incomplete user-visible behavior merges behind a toggle that defaults off (VCS-11).
- Every temporary release flag has a named owner, a removal condition, and a finite removal deadline; the flag and dead code path are removed after rollout or abandonment (VCS-11).
- Long-lived operational kill switches are separate from temporary release flags (VCS-12).
- A flag never bypasses review, required checks, or security gates (VCS-12).

Example: a new export format ships dark behind `export_v2` with `default_state=false`, owner `platform-team`, removal trigger `rollout complete`, and a removal deadline; after rollout, a follow-up pull request deletes the flag and the legacy branch.

## Parallel Work and AI Agents

- Each agent task gets its own branch and its own Git worktree from current `main`; agents never share a working tree or branch (VCS-17).
- Inputs required by an agent: the task description, current `main`, the repository gates, and the branch naming rule.
- Follow the same steps, gates, and review as a human; there is no relaxed agent path (VCS-17).
- Land changes one at a time. After another change merges, re-sync the remaining branch with `main`, rerun the checks, and reopen or refresh the pull request (VCS-09).
- Agents never push directly to `main`, force-push a shared branch, approve or merge their own change, or continue past an ambiguity or consequential conflict without stopping and escalating (VCS-17).

```bash
git worktree add ../wt-task-name -b feat/task-name origin/main
git -C ../wt-task-name status --short --branch
```

Working directory for commands after creation: `../wt-task-name`, the task worktree. Decision point: when the task cannot land in one day, the base is stale, a check fails, or a decision is consequential, stop and escalate. Completion signal: the agent's pull request carries independent human approval, merges, and both the worktree and branch are deleted.

### Agent Publishing Identity

Agents commit and open pull requests under a dedicated GitHub App identity so a human account remains an independent approver and the agent never self-approves (VCS-06, VCS-17). Credentials stay in the untracked `.env` or the shell environment; never commit a private key, token, or client-identifying value (SEC-01, SEC-08).

**Prerequisite**: Every governed consumer repository must vendor `scripts/agent-git-setup.sh` and `scripts/gh_token.py`, which the standard kit installs, and provide an untracked `.env` file or the four `GH_*` variables in the shell environment. Source `scripts/agent-git-setup.sh` before any commit and publish action. If the files are absent, obtain them by re-running kit init from a release bundle or tagged canonical checkout (on a `1.1.0` pin, run `upgrade` first), following [`kit/README.md`](https://github.com/datasardines/agents/blob/v1.2.0/kit/README.md); `upgrade` alone does not install kit files. Never publish under the human `gh` identity and never commit secrets.

Required variables (see [`.env.example`](../../.env.example)):

- `GH_APP_ID` — numeric GitHub App ID.
- `GH_INSTALLATION_ID` — numeric installation ID for the target repository.
- `GH_APP_PEM_PATH` — path to the App private key, such as `~/.config/github-app/agent.pem`.
- `GH_APP_SLUG` — App slug used for the `<slug>[bot]` author identity.

From any worktree, source the setup script once in the shell that commits and publishes:

```bash
source scripts/agent-git-setup.sh
git commit -m "docs(workflow): describe agent publishing identity"
agent_push
agent_pr --base main --title "docs(workflow): describe agent publishing identity" --body "..."
```

The script mints a short-lived installation token with `scripts/gh_token.py`, exports `GH_TOKEN`, pins `GIT_AUTHOR_*` and `GIT_COMMITTER_*` plus repo-local `user.name` and `user.email`, and leaves global `gh` authentication unchanged. `agent_push` refuses to push directly to `main`, and the installation token expires within an hour, so re-source the script in a new shell or long-running task. The pull request still needs approval from a human account, never from the App identity.

## Releases, Hotfixes, and Backports

Default path: release from a protected tag on a known-good trunk commit that passed required gates, and fix forward for defects on the latest release (VCS-13).

```bash
git switch main
git pull --ff-only origin main
git tag -a v1.2.3 -m "Release v1.2.3"
git push origin v1.2.3
gh release create v1.2.3 --title "v1.2.3" --verify-tag
```

Decision point: create a just-in-time release branch only when a concrete release or support constraint requires it. Cut `release/v1.2.0` from a chosen known-good trunk commit, never use it for continuing development, and delete it when support ends (VCS-14).

Backport rule: land the fix on `main` first through a reviewed pull request, then cherry-pick it into the release branch through a reviewed pull request. Never merge `main` into a release branch repeatedly (VCS-15).

```bash
git fetch origin
git switch -c fix/cherry-pick-123 origin/release/v1.2.0
git cherry-pick <trunk-commit-sha>
git push -u origin HEAD
gh pr create --base release/v1.2.0 --fill
```

Support end: `git push origin --delete release/v1.2.0` after the support window closes (VCS-14). Expected result: every release tag points to a gate-passing trunk commit and backports land on trunk first. Completion signal: tag and release exist, backport pull request is merged through review, and the expired release branch is deleted.

The optional diagram shows the release and backport order; the numbered steps above stand alone.

```mermaid
flowchart TD
    A["main passes required gates"] --> B["Tag v1.2.3 on main"]
    B --> C["Release from tag"]
    C --> D["Defect found"]
    D --> E["Fix merged to main"]
    E --> F["Release forward from tag"]
    D --> G["Backport needed on older version"]
    G --> H["Cherry-pick trunk fix to release branch PR"]
    H --> I["Release patch tag"]
    I --> J["Delete release branch at support end"]
```

## Recovery and Failure Modes

| Failure | Decision condition | Recovery action | Completion signal |
|---------|--------------------|-----------------|-------------------|
| Bad squashed merge on `main` | Defect confirmed on trunk | Revert the single merge commit or fix forward; never rewrite trunk history | Revert or fix pull request merged through review; checks pass |
| Stale base or semantic conflict | Branch behind `main` or conflict after clean merge | Rebase or update from current `main`, resolve, rerun required checks | Branch current and checks pass |
| Required check failing | Local or host check fails | Fix the underlying problem, push, and rerun | Required check passes |
| Required check unavailable or broken | Check never reports or is skipped | Block merge; wait for restoration or escalate; never bypass | Check restored and passes, or approved exception recorded |
| Stalled or timed-out merge queue | Queue entry fails or times out | Correct the branch or workflow trigger, re-queue; use strict fallback only when the queue is unavailable | Queue entry merges or strict checks pass |
| Approval dismissed by new push | New commits after review | Request re-review and resolve conversations | Fresh independent approval recorded |
| Secret found in branch or history | Secret scanning or review finds a value | Follow the company security process and existing security clauses; do not rely on rebase-only cleanup | Incident handled and secret remediated per security process |
| Host policy rejection | Branch name, commit metadata, tag, or protection rule rejects the action | Correct the name, commit, or target to the documented convention; do not request or use a silent bypass | Action conforms and the normal pull request or tag path succeeds |
| Real emergency break-glass | Normal flow cannot resolve an urgent incident | Use the named bypass group only under an approved exception, then verify and restore protections | Exception recorded, verification check passes, protections restored |

Working directory: repository root. Escalate through the exception process in [Exceptions and Break-Glass](#exceptions-and-break-glass) rather than inventing a workaround.

## What Works and What Does Not

| Pitfall | Why it conflicts | Mitigation or allowed alternative | Source |
|---------|------------------|-----------------------------------|--------|
| Long-lived feature branches | Delay integration, compound conflicts, and large unreviewable diffs; becomes a parallel integration line | Short-lived branches, decomposition, and default-off flags | [Short-Lived Feature Branches](https://trunkbaseddevelopment.com/short-lived-feature-branches) (accessed 2026-12-21) |
| Branch-per-environment | Turns environments into long-lived parallel lines that drift from trunk | Promote the same artifact through environments; keep the branch model trunk-only | [Thoughtworks deployment pipelines](https://www.thoughtworks.com/insights/blog/enabling-trunk-based-development-deployment-pipelines) (accessed 2026-12-21) |
| Code freezes and integration phases | Batch work and delay feedback, recreating long-lived branches | Keep merging small changes daily; use flags to keep behavior dark | [You're Doing It Wrong](https://trunkbaseddevelopment.com/youre-doing-it-wrong) (accessed 2026-12-21) |
| Repeated merging from trunk or cherry-picking every commit to a release branch | Divergence, noisy history, and a release branch used as a continuing integration line | Fix forward by default; cherry-pick only a reviewed fix after it lands on trunk | [You're Doing It Wrong](https://trunkbaseddevelopment.com/youre-doing-it-wrong) (accessed 2026-12-21) |
| Backporting without fixing trunk first | Lets trunk and released versions diverge and reintroduces the defect | Land the fix on `main` first, then cherry-pick into the release branch through review | [Branch for Release](https://trunkbaseddevelopment.com/branch-for-release) (accessed 2026-12-21) |
| Slow or unreliable CI | Long feedback pushes contributors toward batching and long-lived branches | Invest in fast, parallel, trusted checks; keep local gates matching required checks | [DORA trunk-based development](https://dora.dev/capabilities/trunk-based-development/) (accessed 2026-12-21) |
| Missing feature-flag capability or unowned flag debt | Teams keep branches open when they cannot hide incomplete behavior, or leave permanent flags | Add a simple toggle capability or branch by abstraction; require owner, removal trigger, and deadline | [Mergify feature flags](https://mergify.com/learn/trunk-based-development/feature-flags) (accessed 2026-12-21) |
| Oversized pull requests and slow reviews | Large diffs and heavy review processes create batching and delay integration | Keep changes small, request fast independent review, and decompose work | [DORA trunk-based development](https://dora.dev/capabilities/trunk-based-development/) (accessed 2026-12-21) |
| Multiple developers or agents sharing one branch | One shared branch becomes a de facto integration or release branch | One owner per branch; pairing is the exception; one worktree per agent task | [Short-Lived Feature Branches](https://trunkbaseddevelopment.com/short-lived-feature-branches) (accessed 2026-12-21) |
| Supporting older versions without a narrow release-branch policy | Permanent release branches receive ongoing development and repeated merges | Keep a finite, non-continuing release branch only for a concrete constraint; delete at support end | [Branch for Release](https://trunkbaseddevelopment.com/branch-for-release) (accessed 2026-12-21) |
| Silent gate or protection bypass | Makes gates advisory and hides risk | Use the single exception ledger with approver, expiry, and remediation; never silently weaken checks | [GitHub rulesets: available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) (accessed 2026-12-21) |

## GitHub Host Policies

GitHub is the current host. Repository rulesets are the primary mechanism, targeting `~DEFAULT_BRANCH` for trunk and `refs/tags/v*` for releases, with classic branch protection documented as a fallback where rulesets are unavailable. The full record, exact check names, settings, verification matrix, and plan limitations live in [`.github/branch-protection.md`](../../.github/branch-protection.md).

| Area | Baseline summary |
|------|------------------|
| Trunk rules | Restrict deletions, block force pushes, require linear history, require pull request, restrict updates/creation; no routine bypass |
| Review settings | At least one independent approval, dismiss stale approvals, code-owner review where owners exist, approve most recent push, resolve conversations, squash only |
| Required checks | `markdown-lint`, `link-check`, `structure-and-clause-check`, `exception-ledger`, `secret-scan`, `component-analysis`, `static-security`; skipped or missing checks block |
| Merge queue | Repository-level queue with squash and `merge_group` triggers on required-check workflows; strict up-to-date checks as fallback |
| Tag rules | Restrict creation, update, and deletion of `refs/tags/v*` to authorized bypass; blocks force updates |
| Metadata and signing | Branch-name and Conventional Commit patterns in evaluate mode first where supported; signed commits where signing is provisioned, otherwise recorded decision |
| Automation controls | Least-privilege tokens, SHA-pinned actions, no untrusted code in privileged triggers, code-owner review for workflows and policy files, protected production environment |
| Fallback and limits | Classic branch protection where rulesets are unavailable; plan limits and evaluate-mode notes recorded in the policy record |

Plan limitations: merge queue rules are repository-level only, metadata restrictions are plan-gated and non-retroactive, push rulesets depend on plan and visibility, and merge queues are unavailable on some plans. Enable a queue only after required-check workflows include `merge_group`; otherwise use strict up-to-date checks. Never combine a queue with wildcard classic protection. Silent weakening or bypassing of protections is forbidden (VCS-24).

## Exceptions and Break-Glass

The only exception process is the existing ledger under [`.exceptions/`](../../.exceptions/README.md), validated against the [exception ledger schema](../../specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json). A git-related deviation cites a `VCS-<NN>` clause or `gate:<name>` as `clause_id`. No second git exception process exists (VCS-16, VCS-24).

Break-glass steps when an emergency bypass is unavoidable:

1. Confirm the normal flow cannot resolve the incident and that the bypass is enumerated in the repository policy record.
2. Request an exception entry naming the approving authority, a finite expiry, and a concrete remediation plan; reference `VCS-16`.
3. Use only the named bypass group; no wildcard role and no routine administrator bypass.
4. After the event, run the verification check, restore normal protections, and record the bypass use in the exception record.

Decision point: if no approved exception exists, do not bypass; escalate through the normal path. Completion signal: exception entry visible, expiry set, remediation complete, protections restored and verified.

## Verification

Run from the governed repository root. These commands prove the documents conform and the workflow gates are wired; full scenarios are in the [feature quickstart](https://github.com/datasardines/agents/blob/v1.2.0/specs/002-trunk-based-git-workflow/quickstart.md).

```bash
npm run lint:docs
npm run check:docs
npm run check:ledger
lychee --no-progress --offline AGENTS.md workflows/git/workflow.md .github/branch-protection.md
grep -n 'merge_group' .github/workflows/docs-quality.yml .github/workflows/security.yml
```

Checklist:

- `AGENTS.md` has one `Version Control Workflow` section and unique `VCS` clause IDs.
- This guide has one H1, the metadata table, and all nineteen required sections in order.
- Required check names in the policy record match the workflow job names.
- Both required-check workflows trigger on `merge_group`.
- No required check or protection is skipped, weakened, or silently bypassed.

## References

External sources, all accessed 2026-12-21:

- [Trunk Based Development](https://trunkbaseddevelopment.com/)
- [Short-Lived Feature Branches](https://trunkbaseddevelopment.com/short-lived-feature-branches)
- [Branch for Release](https://trunkbaseddevelopment.com/branch-for-release)
- [You're Doing It Wrong](https://trunkbaseddevelopment.com/youre-doing-it-wrong)
- [Continuous Code Review](https://trunkbaseddevelopment.com/continuous-review)
- [DORA trunk-based development capability](https://dora.dev/capabilities/trunk-based-development/)
- [Thoughtworks deployment pipelines article](https://www.thoughtworks.com/insights/blog/enabling-trunk-based-development-deployment-pipelines)
- [AWS Prescriptive Guidance: trunk strategy](https://docs.aws.amazon.com/prescriptive-guidance/latest/choosing-git-branch-approach/advantages-and-disadvantages-of-the-trunk-strategy.html)
- [Mergify: feature flags and trunk-based development](https://mergify.com/learn/trunk-based-development/feature-flags)
- [GitHub: About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [GitHub: Available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
- [GitHub: Managing a merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- [GitHub: Secure use reference for Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub: Securely using pull_request_target](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)
- [Code Agent Review: trunk-based development with AI coding agents](https://codeagentreview.com/posts/trunk-based-development-with-ai-coding-agents)
- [Collide MCP: trunk-based development with AI coding agents](https://collidemcp.com/blog/trunk-based-development-ai-coding-agents)

Internal policy links:

- [AGENTS.md](../../AGENTS.md)
- [`.github/branch-protection.md`](../../.github/branch-protection.md)
- [`.exceptions/README.md`](../../.exceptions/README.md)
