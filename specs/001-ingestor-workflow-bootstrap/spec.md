# Feature Specification: Ingestor Workflow Bootstrap and Product Starting Point

**Feature Branch**: `001-ingestor-workflow-bootstrap`

**Created**: 2026-12-27

**Status**: Draft

**Input**: User description: "this is a data sardines product and the first one to signify the actual starting point of data sardines work. it's work is to consume from data from various sources, the first one being the mock datasource we have developed using ../data-producer. but before we do real work, let's setup the current way of working in this repo. please see ../agents ../data-producer ../infrastructure if you need guide on how other products set themselves up"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Repository carries and verifies the current Data Sardines standard (Priority: P1)

A maintainer or coding agent clones the repository and immediately finds the organization's agent standard fully vendored inside the root agent guide, a valid pin record, installed kit tooling and prompts, and an evidence-backed local region describing this repository. The local compliance check passes without needing any sibling repository or network access.

**Why this priority**: Every subsequent change in this product depends on the repository being a governed Data Sardines repository. Until the standard, pin, and verification are in place, nothing else can be reviewed or merged under the current way of working.

**Independent Test**: In a fresh clone with no sibling repositories available, read the root agent guide, run the installed compliance check, and confirm it succeeds and reports the standard version and remaining context headroom.

**Acceptance Scenarios**:

1. **Given** a fresh clone of this repository, **When** an agent or contributor opens the root agent guide, **Then** it contains the complete current Data Sardines standard inside the managed markers plus a product-specific local region with no unresolved placeholders.
2. **Given** the initialized repository, **When** the installed compliance check runs, **Then** it exits successfully and reports zero findings.
3. **Given** the repository is initialized again from the same release, **When** initialization completes, **Then** all managed files are byte-identical and no local content is lost.
4. **Given** the managed block, pin record, kit files, or required prompts are altered or missing, **When** the compliance check runs, **Then** it exits non-zero and names the file, rule, and remediation.

---

### User Story 2 - Required quality, security, and standards gates run locally and automatically (Priority: P1)

A maintainer or agent runs one documented set of local commands to reproduce the same checks that gate integration, and proposed changes trigger those checks automatically in the integration pipeline, including recurring security scans.

**Why this priority**: The standard and security obligations are only enforceable when automated checks block failing changes and run without a change. Repositories set up the same way in this organization already expose a consistent local command set.

**Independent Test**: Run each documented local gate command from a clean checkout, then propose a change that fails one gate and confirm the integration pipeline reports the failure and blocks merge.

**Acceptance Scenarios**:

1. **Given** the repository root, **When** the documented local gate commands run, **Then** formatting, documentation linting, link checking, document-structure checking, exception-ledger checking, standards checking, and the project's code quality and test commands all produce the same result as they do in the integration pipeline.
2. **Given** a proposed change to the repository, **When** integration checks execute, **Then** the standards check and the language-appropriate quality and security gates run and a failure blocks merge.
3. **Given** no change is proposed, **When** the recurring security schedule fires, **Then** secret scanning, dependency analysis, and static security analysis still run.
4. **Given** a gate fails, **When** the contributor reads its output, **Then** the finding names the rule, location, and a remediation hint.

---

### User Story 3 - Product governance and contributor workflow artifacts match sibling Data Sardines products (Priority: P2)

A maintainer onboarding a new contributor or agent can point to the repository constitution, the local standards addendum, the exception ledger, the trunk-based workflow documentation, the branch-protection record, the agent publishing identity setup, and the reusable agent prompts, all consistent with how sibling Data Sardines products are set up.

**Why this priority**: Consistent governance artifacts let contributors and agents move between products without relearning local conventions, and let deviations be recorded in one visible, time-bound place. These artifacts depend on the standard and gates from the higher-priority stories.

**Independent Test**: Compare the repository's governance files against the sibling product repositories and the canonical kit, and confirm each required artifact exists, links to the standard where required, contains no placeholder values or secrets, and passes its validation check.

**Acceptance Scenarios**:

1. **Given the repository**, **When** a contributor reads the local addendum, **Then** it links back to the root guide, states the pinned standard version, cites clause identifiers for local rules that narrow the standard, and does not redefine or contradict it.
2. **Given the repository**, **When** a contributor looks for the project constitution, **Then** a ratified product constitution exists whose principles and governance are consistent with the pinned standard and which records version, ratification date, and last-amended date.
3. **Given the repository**, **When** a contributor needs to record a deviation, **Then** a single exception ledger with its schema and validation check exists and every entry requires an approving authority, a finite expiry, and a remediation plan; secret findings are never waivable.
4. **Given the repository**, **When** a contributor reads the branch-protection record, **Then** it documents required check names, trunk and release-tag rules, review policy, automation controls, bypass group, rollout limitations, and the forbidden-action verification matrix, marking host-only settings that need human confirmation.
5. **Given the repository**, **When** an agent needs to publish a change, **Then** the agent publishing identity setup scripts and placeholder environment example are present, `.env` is untracked, and the workflow guide instructs sourcing the setup before committing and publishing.
6. **Given the repository**, **When** an agent looks for project commands, **Then** the standard's reusable prompts (initialization, addendum, verification) and the specification workflow commands are installed alongside the project's own documented commands.

---

### User Story 4 - Product purpose and first data source are recorded as the starting point (Priority: P2)

A contributor or stakeholder opening the repository understands what this product is: the Data Sardines ingestor, the first product that marks the start of actual Data Sardines work, designed to consume data from multiple sources with the first source being the mock datasource produced by the sibling data-producer product. The repository documents this starting point and the integration boundary with the mock datasource without yet implementing real ingestion behavior.

**Why this priority**: The setup work must state what the repository is for so future features and reviewers share the same scope. Actual ingestion behavior is intentionally deferred until the way of working is in place.

**Independent Test**: Read the repository overview and agent guide and confirm they state the product purpose, the multi-source direction, the first mock datasource backed by data-producer, its exposed contract, and that real ingestion behavior is out of scope for this feature.

**Acceptance Scenarios**:

1. **Given the repository**, **When** a reader opens the repository overview, **Then** it states that this is the Data Sardines ingestor product, the first product marking the start of Data Sardines work, consuming data from multiple sources beginning with the mock datasource from data-producer.
2. **Given the repository**, **When** a reader looks for how the first source is reached, **Then** the documented source boundary describes the mock datasource as a clock-advancing, deterministic SolisCloud-compatible HTTP API with a health path, documented endpoints, response envelope, pagination, and authentication layers, and points to the data-producer contract rather than duplicating it.
3. **Given the repository**, **When** the setup feature is reviewed, **Then** no real ingestion pipeline, storage, or production data source is implemented, and the documentation states that real work follows this setup.

---

### Edge Cases

- When the repository already contains a hand-written root agent guide without managed markers, initialization must not overwrite it; its content is migrated into the local region with the managed block added, preserving every product-specific instruction.
- When local agent guidance would grow beyond the standard's context budget, local detail moves to the separate addendum rather than expanding the root guide past the limit.
- When a local rule would conflict with a standard clause, work stops and escalates with the clause identifier instead of recording contradictory guidance.
- When the standard kit is re-run on an initialized repository, output is byte-identical and local content outside the managed markers is untouched.
- When required repository-host settings such as rulesets or tag protection cannot be proven from repository files, they are recorded as unverifiable and listed for human confirmation rather than reported as compliant.
- When no exceptions exist, the exception ledger directory and schema remain discoverable so a future deviation can be recorded.
- When a secret is detected, it is removed and handled through the security process, never waived through the exception ledger.
- When the mock datasource is unavailable or not running, the repository setup still passes all compliance and quality checks because the datasource is external and optional for setup verification.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The repository MUST carry the complete current Data Sardines agent standard inside the managed markers of the root agent guide, with a valid pin record, installed kit files, and installed reusable agent prompts.
- **FR-002**: The root agent guide MUST contain exactly one product heading and MUST contain no unresolved template placeholders; every local product summary, stack, path, and command MUST be backed by repository evidence.
- **FR-003**: The installed compliance check MUST exit successfully on the repository and MUST work offline from committed files alone.
- **FR-004**: The repository MUST expose a documented single local command set covering documentation lint, link check, document structure, exception ledger, standards compliance, formatting, static analysis, type checking, dependency vulnerability analysis, static security analysis, tests, and secret scanning, producing the same results as the integration pipeline.
- **FR-005**: The repository MUST run its standards check and quality and security gates automatically on proposed changes as merge-blocking checks, and MUST run security scans on a recurring schedule.
- **FR-006**: The repository MUST provide a separate standards addendum that links back to the root agent guide, states the pinned standard version, cites clause identifiers for narrowed rules, and does not redefine or contradict the standard.
- **FR-007**: The repository MUST provide a product constitution whose principles and governance are consistent with the pinned standard and which records its version, ratification date, and last-amended date.
- **FR-008**: The repository MUST provide a single exception ledger with a documented schema and an automated validation check; each entry MUST name the clause or gate, justification, requester, approving authority, creation date, finite expiry, remediation plan, and status, and secret findings MUST NOT be waivable.
- **FR-009**: The repository MUST include a versioned branch-protection record documenting required check names, trunk and release-tag rules, review and signature policy, automation controls, bypass group, rollout limitations, and the forbidden-action verification matrix, and MUST mark host-only settings requiring human confirmation.
- **FR-010**: The repository MUST install the agent publishing identity tooling and a placeholder environment example, MUST keep local credential files untracked, and MUST document sourcing the setup before committing or publishing.
- **FR-011**: The repository MUST document the trunk-based change workflow, including branch naming, pull-request review, squash-only linear integration, and the specification-driven feature workflow with its feature directories.
- **FR-012**: The repository MUST document its purpose as the Data Sardines ingestor, the first product marking the start of Data Sardines work, consuming from multiple sources beginning with the mock datasource from the data-producer product.
- **FR-013**: The documented first-source boundary MUST describe the mock datasource's deterministic, clock-advancing behavior, health path, SolisCloud-compatible endpoints, response envelope, cursor pagination, and authentication layers by referencing the data-producer contract rather than duplicating it.
- **FR-014**: This feature MUST NOT implement real ingestion behavior, persistent storage, or production data sources, and MUST preserve any compatible existing repository files and history.
- **FR-015**: All example values, configuration templates, and committed data MUST be synthetic placeholders or openly licensed demo content; real credentials, client data, and personal data MUST NOT enter the repository.

### Key Entities

- **Root Agent Guide**: The repository entry point containing the product-specific local region outside managed markers and the pinned standard inside them.
- **Standard Pin and Kit**: The state record and vendored kit files that prove the exact standard version, content hash, and installed tooling.
- **Standards Addendum**: Separate file adding repository-local detail that narrows or supplements the standard without contradicting it.
- **Project Constitution**: Product-level governance document recording principles, constraints, and amendment history consistent with the standard.
- **Exception Entry**: One time-bounded, approved deviation record in the single exception ledger.
- **Branch-Protection Record**: Versioned document describing host protection settings and the verification matrix.
- **Agent Publishing Identity**: Setup scripts, token helper, and placeholder environment example that make agent publishing use the bot identity.
- **Gate**: One required verification capability run locally and in automation with an actionable finding format.
- **Mock Data Source**: The external data-producer product exposing deterministic SolisCloud-compatible telemetry for a simulated residential inverter plant, used as the first source the ingestor will consume.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The offline compliance check exits successfully on a fresh clone and reports the pinned standard version with at least the minimum required remaining context headroom.
- **SC-002**: Zero unresolved placeholders remain in the root agent guide, and 100% of stated local facts and commands are traceable to files in this repository.
- **SC-003**: One documented local command set reproduces every merge-blocking check, and a change failing any required check is blocked from merge.
- **SC-004**: Security scans still run on the recurring schedule with no proposed change.
- **SC-005**: Every deviation record is attributable to an approving authority, has a finite expiry, and stops waiving automatically at expiry or revocation; no secret finding is waived.
- **SC-006**: A compliance review reports zero breached obligations enforceable by repository files or automation, with every remaining item marked unverifiable and assigned for human confirmation.
- **SC-007**: A reader can identify the product purpose, the multi-source direction, and the first mock data source, plus how to reach its documented contract, from the repository documentation alone.
- **SC-008**: No ingestion implementation, storage, or production data source is introduced by this setup feature, and existing repository history and compatible files remain intact.
- **SC-009**: Zero real credentials, client-identifying data, or non-synthetic committed data are present in the repository or its templates.

## Clarifications

### Session 2026-12-27

- Q: Which standard release should the repository pin? → A: The current standard version on the canonical `datasardines/agents` main line (`v1.2.0`), including the agent publishing identity tooling, rather than the older `v1.1.0` tag used by sibling products.
- Q: What stack and project scaffold should this setup feature introduce? → A: Python 3.14 managed with `uv`, matching the sibling data-producer product and the repository's Python `.gitignore`; a minimal importable package and smoke test only, with no ingestion behavior, so the quality gates are real and passing.
- Q: How should documentation and governance checks be run locally? → A: Node.js npm scripts mirroring the sibling infrastructure repository (documentation lint, document structure, exception ledger, standards check) plus Python for the structure and ledger scripts, with a pinned lockfile.
- Q: Should this feature apply live GitHub host protections (rulesets, required checks, tag rules)? → A: No. Record the exact required check names and host settings in the branch-protection record, probe the live repository state read-only, mark host enablement as unverified pending maintainer action, and report it to the CTO.
- Q: Should changes be committed, pushed, or opened as a pull request during this run? → A: Only after CTO approval; implementation stays in the working tree on the change branch until verified.

## Assumptions

- The canonical current standard version is the one on the `main` line of the sibling `../agents` repository (`v1.2.0`); because no release tag or bundle is published for it yet, initialization uses a deterministic release bundle built from a clean local checkout at that version, matching how the kit requires a tagged checkout or bundle.
- Sibling products `../data-producer` and `../infrastructure` are reference examples of the expected repository layout, gate commands, workflows, and governance artifacts; their product-specific rules are not copied where they do not apply here.
- The language and toolchain for the ingestor product follow the sibling Python product conventions (Python 3.14 managed with uv) unless future product work establishes another need; the product stack is documented from repository evidence when it exists.
- The mock datasource from `data-producer` is a separate external service accessed over its documented HTTP contract; the repository does not vendor or start it as part of setup verification.
- Host-level settings such as repository rulesets, tag protection, and merge-queue configuration cannot be proven from repository files and require human confirmation.
- Documentation linting, link checking, document-structure checks, and executable identity projects follow the canonical kit's npm-based scripts as installed from the standard kit, matching sibling product repositories.
- No product behavior is expected from this feature; it intentionally precedes real ingestor work.
