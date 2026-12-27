# data-ingestor Agent Guide

Standard: v1.2.0 (v1.2.0), pinned in `.agents/standard.json`.

Data Sardines ingestor: first product, start of Data Sardines work; multi-source, first the mock datasource from data-producer ([README.md](README.md)).
Python 3.14/uv; `src/data_ingestor/` scaffold only.
Gates: `./.agents/kit/agent-setup.sh check`; npm run lint:docs/check:docs/check:ledger/check:standards; full table in [agents-addendum.md](agents-addendum.md).
- Publishing identity: source `scripts/agent-git-setup.sh` before committing and publishing; credentials in untracked `.env` or env; never use human `gh`.

<!-- BEGIN datasardines:standard v1.2.0 -->
## Agent Operating Guidelines

| Field | Value |
|-------|-------|
| Scope | All software repositories under the Data Sardines organization, including code, configuration, infrastructure, and documentation. |
| Audience | Human developers and AI coding agents. |
| Owner | Platform Engineering. |
| Status | active |
| Version | 1.2.0 |
| Last amended | 2026-12-25 |

This is a living standard. It is active, reviewed on change, and amended in place as described in [Change and Amendment Process](#change-and-amendment-process).

### Purpose and Scope

This document is the single authoritative operating standard for how work is performed in Data Sardines software repositories. It tells a human developer or an AI agent what principles govern design, which automated quality and security gates apply, how performance and documentation are judged, how exceptions are approved, and how the standard itself changes.

It governs every proposed change to a governed repository: application code, tests, build and CI configuration, infrastructure definitions, and repository documentation. It does not govern product requirements, hiring, or finance; those have their own owners. It does not redefine the company security process; it requires contributors to use it.

Repository-specific addenda are permitted only as separate files that point back to this document. They may add local detail but may not contradict or redefine a clause. Where this document and an addendum disagree, this document prevails until one of them is amended.

- **ENF-01** (MUST): A governed repository's addenda reference this document and MUST NOT redefine or contradict a clause. Rationale: Competing definitions cause drift and make review inconsistent. Verified by: docs-quality structure check and reviewer confirmation.

### Normative Vocabulary

The following terms carry a fixed obligation strength. A statement that uses none of these terms is informative, not normative. Domain terms are defined where they first appear so a new reader or agent needs no private context.

| Term | Meaning |
|------|---------|
| MUST | An absolute requirement. A change that does not satisfy it cannot merge without an approved exception. |
| MUST NOT | An absolute prohibition. A change that violates it cannot merge without an approved exception. |
| SHOULD | A strong expectation. A deviation requires a recorded justification but is not a merge blocker by itself. |
| SHOULD NOT | A strong discouragement. A deviation requires a recorded justification. |
| MAY | A genuine option. No justification is required either way. |

Every normative rule is written as a list item in this form:

```text
- **<AREA>-<NN>** (<LEVEL>): <single testable obligation>. Rationale: <why it exists>. Verified by: <gate or check>.
```

`AREA` is one of `MAINT`, `AUTO`, `SEC`, `PERF`, `DOCS`, `VCS`, or `ENF`. `NN` is a zero-padded two-digit number that is unique across the document. `LEVEL` is one of the terms above.

- **ENF-02** (MUST): Every normative statement use a term from this vocabulary and the clause format above, with a unique identifier. Rationale: Testable, citable rules let reviewers, gates, and exception records refer to the same obligation. Verified by: clause format and duplicate-identifier check in the docs-quality workflow.

### Maintainability and Design

Software must be easy to maintain across a polyglot ecosystem. The default is the simplest design that meets the current need, with duplication removed only when it is real.

#### Design Principles

- **MAINT-01** (MUST): Apply DRY, YAGNI, and KISS together, and MUST NOT apply one principle to the detriment of another without a recorded justification. Rationale: Each principle bounds the others; unexamined application produces either duplication or over-abstraction. Verified by: design review against the tie-break ladder.
- **MAINT-02** (MUST NOT): Add functionality, configuration, or an abstraction that no demonstrated current need requires. Rationale: Speculative features and generality add maintenance cost without present value. Verified by: design review.
- **MAINT-03** (MUST): Prefer the simplest sufficient design over a more elaborate one that serves the same current need. Rationale: Simplicity lowers defect rate and review cost. Verified by: design review.
- **MAINT-04** (MUST): Consolidate genuinely repeated logic at a coherent shared boundary rather than copying it. Rationale: Duplication multiplies the cost of every future change. Verified by: design review.
- **MAINT-05** (MUST NOT): Introduce a general abstraction before the third real occurrence or a clear, named boundary exists. Rationale: Premature abstraction locks in assumptions that the second and third use cases would have corrected. Verified by: design review.

#### Tie-Break Ladder

When principles conflict, resolve the conflict by this ordered precedence, highest first. A deviation from the ladder requires the justification that MAINT-06 and MAINT-07 define.

- **MAINT-06** (MUST): Resolve conflicting design principles using this tie-break ladder: (1) security and confidentiality; (2) correctness and passing gates; (3) simplicity and readability; (4) reuse when duplication is genuinely repeated; (5) performance; (6) documentation depth. Rationale: A stated order turns opinion into a repeatable decision rule. Verified by: design review; deviations recorded in the pull request.
- **MAINT-07** (MUST): Record a written justification in the change when a design deviates from the tie-break ladder. Rationale: Traceable reasoning lets reviewers judge the tradeoff and future maintainers understand it. Verified by: review of the change description.

Within the ladder, YAGNI outranks DRY and KISS outranks DRY: do not abstract until the third real occurrence or a clear boundary, and keep the simplest sufficient design.

- **MAINT-08** (MUST NOT): Let simplicity, reuse, or performance override security, confidentiality, or correctness. Rationale: These are the highest rungs of the ladder; trading them away is not a valid simplification. Verified by: security gates and design review.

### Automated Quality Gates

Automation carries verification. Contributors do not have to remember to run checks, and no change merges on a failing or skipped required gate.

#### Required Gates

- **AUTO-01** (MUST): Run formatting, static analysis, type checking, and automated tests automatically on every proposed change. Rationale: Automatic, uniform checks remove cognitive burden and inconsistency. Verified by: docs-quality and repository quality workflows on `pull_request`.
- **AUTO-02** (MUST): Block merge while any required quality gate fails. Rationale: A non-blocking gate is advisory and cannot enforce the standard. Verified by: required status checks and branch protection.
- **AUTO-03** (MUST): Run the same required gates again before release and automate deployment through the delivery pipeline rather than performing it manually. Rationale: Re-running before release prevents drift between merge and deploy. Verified by: release workflow and required checks.

A non-normative mapping of gate capabilities to example tools follows. Repositories choose conforming tools for their ecosystem.

| Capability | Example tools |
|------------|---------------|
| Formatter | Prettier, Black, gofmt, rustfmt |
| Linter | ESLint, Ruff, golangci-lint, Clippy |
| Type checker | TypeScript, mypy, Pyright |
| Test runner | Vitest, pytest, `go test`, `cargo test` |
| Secret scanner | gitleaks, TruffleHog |
| Component analyzer | Dependabot, Trivy, OSV-Scanner |
| Static security analyzer | Semgrep, CodeQL |

#### Reporting and Reproducibility

- **AUTO-04** (MUST): Report each failure with the specific rule, the location, and a remediation hint. Rationale: Actionable output lets a contributor fix the problem without guessing. Verified by: gate output and quickstart scenario 5.
- **AUTO-05** (MUST NOT): Silently skip, suppress, or locally disable a required check; a skipped required check is treated as a failure. Rationale: Silent bypass defeats the automation model and hides risk. Verified by: workflow configuration and branch protection.
- **AUTO-06** (MUST): Provide a documented way to run the same gates locally with the same result. Rationale: Local reproducibility shortens the fix loop and keeps agents and humans self-sufficient. Verified by: the local commands below.
- **AUTO-07** (SHOULD): Report the first complete check result within 10 minutes of change submission for at least 95% of changes. Rationale: Prompt feedback keeps the workflow cognitively light. Verified by: quickstart scenario 9.
- **AUTO-08** (MUST): When a required gate is broken or unavailable, block merge until it is restored rather than bypassing it. Rationale: An unavailable gate must not become a silent skip. Verified by: branch protection and the exception process.

#### Run the Gates Locally

From the governed repository root:

```bash
npm ci
pip install pyyaml==6.0.4
npm run lint:docs
lychee --no-progress --offline AGENTS.md
npm run check:docs
npm run check:ledger
```

These commands install the pinned toolchain, lint Markdown, check links, verify heading structure and clause identifiers, and confirm no approved exception has expired. A repository also exposes its own formatter, linter, type checker, and test commands here or in its addendum so the same gates run locally.

### Security Gates

Security is verified on every change and on a recurring schedule, because new vulnerabilities are disclosed outside change time.

#### Required Scans

- **SEC-01** (MUST): Scan every proposed change for exposed secrets. Rationale: Credentials in a change are cheap to remove before merge and costly after. Verified by: secret-scanning job on `pull_request`.
- **SEC-02** (MUST): Analyze third-party components for known vulnerabilities on every proposed change. Rationale: Most code depends on external packages, and stale dependencies carry known risk. Verified by: component-analysis job on `pull_request`.
- **SEC-03** (MUST): Run static security analysis for common insecure patterns on every proposed change. Rationale: Pattern-level defects are detectable before runtime. Verified by: static-security job on `pull_request`.
- **SEC-04** (MUST): Run secret scanning, component analysis, and static security analysis on a recurring schedule in addition to change time. Rationale: Newly disclosed vulnerabilities and historical leaks appear between changes. Verified by: scheduled `security` workflow.

#### Triage and Exceptions

- **SEC-05** (MUST): Triage security findings by severity and block merge on high or critical findings. Rationale: Severity-driven thresholds focus effort on the highest risk. Verified by: scanner severity thresholds and branch protection.
- **SEC-06** (MUST): Record, approve, time-bound, and make visible every security exception through the single exception process in [Exceptions and Enforcement](#exceptions-and-enforcement). Rationale: Unrecorded waivers become permanent, invisible bypasses. Verified by: exception ledger validation.

#### Secrets in History

- **SEC-07** (MUST): Disclose a detected secret or sensitive value through the company security process and remediate it immediately, including when the finding appears only in repository history. Rationale: Blocking a new change does not remove an existing exposure. Verified by: incident record and the security process.
- **SEC-08** (MUST): Use synthetic placeholder values in every example and MUST NOT include real credentials, secrets, or client-identifying data. Rationale: This repository is widely consumed; one real value propagates everywhere. Verified by: secret scanning and review.

### Performance Standards

Defaults shape outcomes. Choose the faster option where measured need supports it, and make the choice checkable.

- **PERF-01** (MUST): Prefer asynchronous or non-blocking execution for I/O-bound or concurrency-limited work unless a documented reason rules it out. Rationale: Blocking I/O wastes capacity at the points where latency accumulates. Verified by: design review.
- **PERF-02** (MUST): For data-intensive work, prefer a materially higher-performance library over a conventional default when it fits the task, such as a columnar dataframe library over a row-oriented one. Rationale: The default choice often determines whether a workload scales. Verified by: design review and benchmark evidence.
- **PERF-03** (MUST): Justify a conventional or slower choice by measured need or a concrete constraint rather than preference. Rationale: Unmeasured preference is how avoidable slowness enters a codebase. Verified by: review of the change description.
- **PERF-04** (MUST): State the expected load or latency target for a performance-sensitive change. Rationale: A stated target turns performance from opinion into a checkable claim. Verified by: review of the change description.
- **PERF-05** (MUST): Include a way to verify the stated performance target, such as a benchmark or load test. Rationale: An unverified target cannot be confirmed or regressed against. Verified by: the referenced benchmark or test.
- **PERF-06** (MUST): Record a justified exception when a performance default does not fit the task. Rationale: A documented exception preserves the default's signal while allowing real constraints. Verified by: review of the change description.

### Documentation Standards

Clear naming and structure are the primary documentation. A comment is the fallback when code cannot express intent.

- **DOCS-01** (MUST): Use clear naming and structure as the first and primary means of documentation. Rationale: Self-describing code stays correct as it changes and needs no separate maintenance. Verified by: review.
- **DOCS-02** (MAY): Write a comment only when intent, a tradeoff, or a constraint cannot be expressed in code. Rationale: Comments are justified by information the code cannot carry. Verified by: review.
- **DOCS-03** (MUST): Explain why, not what, when a comment is required. Rationale: The code already states what it does; the comment adds the reasoning it cannot. Verified by: review.
- **DOCS-04** (MUST NOT): Keep a comment that restates what the code already says; remove it. Rationale: Restating comments add noise and drift out of date. Verified by: review.
- **DOCS-05** (MUST): Apply this rule consistently in review for both human and agent contributions. Rationale: Consistent application prevents both bare code and comment noise. Verified by: sample review against these clauses.

### Version Control Workflow

Every governed repository uses one trunk-based workflow for human contributors and AI agents alike. The operational procedure is [workflows/git/workflow.md](https://github.com/datasardines/agents/blob/v1.2.0/workflows/git/workflow.md). This section is authoritative; where the guide and this section disagree, this section prevails, and the guide defines no obligation of its own.

#### Trunk and Branches

- **VCS-01** (MUST): Use exactly one durable trunk named `main` as the only integration target in each governed repository, and MUST NOT keep a parallel integration branch such as `develop` or a long-lived feature branch. Rationale: A second integration line doubles integration distance and recreates delayed feedback. Verified by: repository ruleset targeting `~DEFAULT_BRANCH`, workflow guide, and review.
- **VCS-02** (MUST): Cut every change branch from current trunk in the repository's default branch, scope it to one logical change with one owner (one developer plus their agents, or a pair), and target same-day integration with a two-day maximum; an agent-created branch MUST merge or close within one day. Rationale: Short-lived, owned branches keep changes small, reviewable, and cheap to integrate; longer-lived work belongs behind flags or in decomposed steps. Verified by: pull request metadata, review, and branch lifetime check.
- **VCS-03** (MUST): Name change branches `type/short-description` with lowercase ASCII letters, digits, dots, and hyphens, where `type` is one of `feat`, `fix`, `docs`, `chore`, `refactor`, `perf`, `test`, `build`, `ci`, or `revert`. Rationale: Portable, descriptive names make ownership and intent visible and enforceable by host metadata rules. Verified by: host branch-name rules where available and review.
- **VCS-04** (MUST): Delete a merged or closed change branch and MUST NOT reuse it for later work. Rationale: Stale branches invite accidental pushes and hide the true state of in-flight work. Verified by: automatic head-branch deletion and post-merge cleanup step.
- **VCS-05** (MUST): Integrate every change into trunk through a reviewed pull request, and MUST NOT push directly to trunk, force-push trunk, or delete trunk. Rationale: The pull request is the review boundary where checks and independent approval gate integration. Verified by: required pull request, update restriction, non-fast-forward block, and deletion restriction.
- **VCS-06** (MUST): Require at least one independent approving review, dismiss stale approvals when new commits are pushed, require code-owner review where ownership exists, require approval of the most recent reviewable push, and require all review conversations to be resolved before merge. Rationale: Approval must cover the exact diff that merges; authors and agents must never self-approve. Verified by: repository ruleset review settings and review.
- **VCS-07** (MUST): Keep trunk releasable by requiring every repository required quality and security gate to pass before any merge, and treat skipped, missing, or unavailable required checks as blocking. Rationale: Trunk is the integration point from which releases are cut; a broken trunk blocks the whole team. Verified by: required status checks and branch protection.
- **VCS-08** (MUST): Require linear trunk history with one squashed, revertible commit per pull request, permit squash merging only, disable merge commits and rebase merging, and automatically delete the head branch after merge. Rationale: One reviewed decision maps to one revertible unit and a readable linear history. Verified by: required linear history rule, repository merge settings, and automatic branch deletion.

#### Integration and History

- **VCS-09** (MUST): Keep each change branch current with trunk by rebasing or updating from trunk, and rerun the required checks after the update; a stale base MUST be updated before merge unless the merge queue validates the entry against latest trunk. Rationale: Up-to-date validation prevents clean merges that still break trunk. Verified by: required branches-up-to-date setting or merge queue entry.
- **VCS-10** (MUST): Force-push only an owned, unmerged change branch after a rebase and MUST NOT force-push trunk or a shared branch; write commit messages and pull request titles in Conventional Commits style, and state intent, reason, risk, verification, and rollback or why none is needed in the pull request description. Rationale: Rewriting shared history is destructive, while intent and evidence let a reviewer assess the change without private context. Verified by: review, host commit-metadata rules where available, and repo merge settings.

#### Incomplete and Large Work

- **VCS-11** (MUST): Merge incomplete user-visible behavior only behind a feature flag or equivalent toggle that defaults off; give every temporary release flag a named owner, a removal condition, and a finite removal deadline; decompose work that cannot land within the branch lifetime limit or use branch by abstraction when the change cannot be toggled at runtime; permit throwaway spikes only as short-lived branches that are never merged; remove the flag and its dead code path after rollout or abandonment. Rationale: Flags and abstraction let small integrated steps continue while keeping trunk releasable, and owned removal prevents flag debt. Verified by: review, flag records, and repository gates.
- **VCS-12** (MUST): Separate long-lived operational kill switches from temporary release flags, and MUST NOT use a flag to bypass review, required checks, or security gates. Rationale: Operational controls live longer than release flags, and toggles change runtime behavior, not review or gate obligations. Verified by: design review and required checks.

#### Releases and Recovery

- **VCS-13** (MUST): Release from a protected tag on a known-good trunk commit that passed the required quality and security gates, and fix defects on the latest release by fixing forward on trunk and releasing forward or tagging a new patch from trunk. Rationale: Releasing from gate-passing trunk commits keeps the released artifact aligned with tested integration. Verified by: release workflow, tag ruleset, and release records.
- **VCS-14** (MUST): Permit a just-in-time release branch only when a concrete release or support constraint requires it, cut it from a chosen known-good trunk commit, never use it as a continuing development target, and delete it when its support window ends. Rationale: A narrow, finite maintenance branch serves versioned support without recreating a parallel integration line. Verified by: branch inventory, repository ruleset, and review.
- **VCS-15** (MUST): Land a backport fix on trunk first and then cherry-pick it into a release branch through a reviewed pull request, and MUST NOT merge trunk into a release branch repeatedly or cherry-pick every commit since the branch point. Rationale: Trunk-first fixes prevent divergence between trunk and released versions. Verified by: pull request history and review.
- **VCS-16** (MUST): Recover from a bad merge on trunk by reverting the single squashed merge commit or fixing forward and MUST NOT rewrite trunk history; route urgent fixes through the same pull request and required checks; use break-glass bypass only under an approved, time-bound exception from the single ledger, followed by a verification check and restoration of protections. Rationale: Revertible commits and an auditable exception path preserve traceability and prevent permanent bypass. Verified by: recovery procedure, exception ledger, and review.

#### Human and Agent Parity

- **VCS-17** (MUST): Apply identical obligations to human contributors and AI agents, giving each agent task its own branch and Git worktree from current trunk, and MUST NOT allow an agent to push directly to trunk, force-push a shared branch, approve or merge its own change, or proceed past an ambiguity or consequential conflict without stopping and escalating. Rationale: Parity prevents a weaker agent path and an isolated worktree prevents parallel agents from overwriting each other's files or state. Verified by: workflow guide, review, and host policy.

#### Git Host Enforcement

- **VCS-18** (MUST): Configure a repository ruleset targeting `~DEFAULT_BRANCH` (or the documented classic branch-protection fallback where rulesets are unavailable) that restricts deletions, blocks force pushes, requires linear history, requires a pull request before merging with at least one independent approval, dismisses stale approvals, requires code-owner review where owners exist, requires approval of the most recent reviewable push, requires conversation resolution, restricts updates and creations, allows squash merge only, enables automatic head-branch deletion, and grants no standing routine bypass; verify aggregate rules after rollout. Rationale: Host-enforced rules make safe Git practice mechanical rather than dependent on memory. Verified by: repository ruleset settings and verification matrix.
- **VCS-19** (MUST): Protect release tags matching the repository's release pattern (`refs/tags/v*` by default) with a tag ruleset that restricts creation, update, and deletion to an authorized maintainer or release-automation bypass, blocks force updates, and requires every release tag to point to a trunk commit that passed the required gates. Rationale: Tags are mutable unless protected, and release integrity depends on authorized, gate-passing tag creation. Verified by: tag ruleset and release workflow.
- **VCS-20** (MUST): Constrain repository automation so workflow tokens default to least privilege with explicit per-job elevation, third-party actions and reusable workflows are pinned to full-length commit SHAs from the official repository or a vetted lockfile, untrusted pull request code is never checked out and executed with secrets or write tokens in privileged triggers, workflow and policy files require code-owner review, and production deployment runs in a protected environment with a manual reviewer. Rationale: A mutable or over-privileged workflow is a supply-chain path into trunk. Verified by: workflow configuration and code-owner rules.
- **VCS-21** (MUST): Enforce branch-name and Conventional Commit metadata conventions through host rules only where plan and organization support them, introduce them in evaluate or report-only mode first where available, document that they apply forward only and do not rewrite existing history, and require signed or verified commits where signing is provisioned or otherwise record the decision and a time-bound exception. Rationale: Metadata and signature controls add traceability without retroactive history rewrites or unprovisioned hard blockers. Verified by: ruleset settings, policy record, and exception ledger.
- **VCS-22** (MUST): Require all repository required status checks to pass, treat skipped, cancelled, missing, or unavailable required checks as blocking, require the branch to be up to date with trunk or merged through a merge queue, and enable a merge queue only after every required-check workflow triggers on `merge_group` and without conflicting organization-level queue rules or wildcard classic protection patterns. Rationale: Strict or queued checks prevent clean merges that still break trunk, and merge-group triggers keep a queue from stalling. Verified by: required-check workflows and merge queue settings.
- **VCS-23** (MUST): Record the exact required check names, trunk and tag rule settings, merge queue decision or fallback, review and signature policy, automation controls, bypass group, rollout and known plan limitations, and the forbidden-action verification matrix in `.github/branch-protection.md` alongside the existing branch-protection record. Rationale: A versioned, reviewable record makes host configuration auditable and verifiable. Verified by: policy record and docs-quality checks.

#### Silent Bypass Prohibition

- **VCS-24** (MUST NOT): Silently weaken, disable, skip, or bypass a host protection, required check, or the recorded policy baseline to make a change pass, including by changing workflow configuration, ruleset settings, or bypass permissions without a recorded exception. Rationale: Silent bypass makes protections advisory and hides risk. Verified by: workflow review, branch protection, and the exception ledger.

### Exceptions and Enforcement

Automated gates and review enforce this standard. The only way to deviate is the single exception process below.

- **ENF-03** (MUST): Enforce the rules through automated gates and reviewed changes; treat an advisory-only gate as non-conforming unless an approved exception exists. Rationale: Review alone is inconsistent and forgettable; enforcement must be mechanical by default. Verified by: branch protection and required status checks.
- **ENF-04** (MUST): Use exactly one exception process: one YAML entry per exception under `.exceptions/`, validated against the [exception ledger schema](https://github.com/datasardines/agents/blob/v1.2.0/specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json) and described in [`.exceptions/README.md`](https://github.com/datasardines/agents/blob/v1.2.0/.exceptions/README.md). Rationale: A single visible ledger is auditable and cannot silently diverge from the standard. Verified by: exception-ledger job.
- **ENF-05** (MUST): Have each exception name the approving authority, carry a finite expiry, include a remediation plan, and remain visible in the repository. The approving authority is the Platform Engineering maintainers. Rationale: Attributed, time-bounded, visible waivers prevent permanent bypass. Verified by: schema validation and review.
- **ENF-06** (MUST): Treat an approved exception past its expiry, or a revoked exception, as no waiver; the gate blocks again until a new approval exists. Rationale: Expiry is what keeps a waiver temporary. Verified by: gate re-run in quickstart scenario 7.

### Agent Operating Rules

An agent follows this standard exactly as a human does. There is no separate agent policy.

- **ENF-07** (MUST): Apply the same obligations as a human contributor, with no relaxed or separate rules. Rationale: Parity keeps behavior consistent for every contributor. Verified by: review and gate equality.
- **ENF-08** (MUST): Prefer automated verification over manual checks when either can establish compliance. Rationale: Automation is reproducible and reduces cognitive load. Verified by: review.
- **ENF-09** (MUST NOT): Silently bypass, disable, skip, or weaken a gate, including by changing its configuration to pass. Rationale: A silent bypass hides risk and violates the enforcement model. Verified by: workflow review and branch protection.
- **ENF-10** (MUST): Stop and escalate instead of guessing when instructions conflict, context is missing, or a proposed deviation would be consequential, such as weakening a security or quality gate. Rationale: Bounded escalation prevents high-impact errors from a wrong guess. Verified by: quickstart scenario 10.

### Change and Amendment Process

This document changes like any governed artifact: reviewed, justified, versioned, and with dependents updated in the same change.

- **ENF-11** (MUST): Propose every change to this document as a reviewed pull request with a written rationale for the change. Rationale: Review and rationale make each edit attributable and reversible. Verified by: pull request review.
- **ENF-12** (MUST): Bump the semantic version and update the `Version` and `Last amended` metadata in the same change whenever normative text changes. Rationale: Version and date let consumers know which standard they follow. Verified by: review of the metadata block.
- **ENF-13** (MUST): Update every dependent reference in the same change when a clause is added, renumbered, or removed. Rationale: Stale references break traceability between the standard and its consumers. Verified by: link check and review.
- **ENF-14** (MUST): Resolve contradictory guidance by amending this document, not by adding a competing copy, and mark removed guidance as deprecated with a link to its replacement. Rationale: A single amendment point is what keeps this the source of truth. Verified by: single-source review and docs-quality check.
<!-- END datasardines:standard -->

<!-- Local footer: keep local pointers outside markers; kit operations preserve them. -->
