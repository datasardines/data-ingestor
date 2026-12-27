import re
import sys
from pathlib import Path

SCHEMA_COPIES = [
    Path(".github/schemas/exception-ledger.schema.json"),
    Path("specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json"),
]

REQUIRED_H2 = ["Agent Operating Guidelines"]

REQUIRED_H3 = [
    "Purpose and Scope",
    "Normative Vocabulary",
    "Maintainability and Design",
    "Automated Quality Gates",
    "Security Gates",
    "Performance Standards",
    "Documentation Standards",
    "Version Control Workflow",
    "Exceptions and Enforcement",
    "Agent Operating Rules",
    "Change and Amendment Process",
]
CLAUSE_AREAS = ["MAINT", "AUTO", "SEC", "PERF", "DOCS", "VCS", "ENF"]
CLAUSE_ID = re.compile(r"\*\*((?:MAINT|AUTO|SEC|PERF|DOCS|VCS|ENF)-[0-9]{2})\*\*")

REQUIRED_WORKFLOW_H2 = [
    "Source of Truth and Scope",
    "Prerequisites",
    "Quick Start",
    "Branch and Commit Model",
    "Start from Current Trunk",
    "Create a Short-Lived Change Branch",
    "Make Commits and Keep the Branch Current",
    "Run Local Checks and Open a Pull Request",
    "Review, Merge Queue, and Merge",
    "Verify and Clean Up",
    "Handling Incomplete or Large Work",
    "Parallel Work and AI Agents",
    "Releases, Hotfixes, and Backports",
    "Recovery and Failure Modes",
    "What Works and What Does Not",
    "GitHub Host Policies",
    "Exceptions and Break-Glass",
    "Verification",
    "References",
]
METADATA_ROWS = [
    "Name",
    "Description",
    "Scope",
    "Audience",
    "Owner",
    "Status",
    "Version",
    "Last amended",
    "Normative source",
]
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def metadata_value(lines, label):
    prefix = f"| {label} |"
    row = next((line for line in lines if line.startswith(prefix)), None)
    if row is None:
        return None
    cells = [c.strip() for c in row.split("|")]
    return cells[2] if len(cells) > 2 else ""


def check_workflow(path):
    lines = open(path, encoding="utf-8").read().splitlines()

    if not lines or lines[0] != "# Git Workflow":
        print(f'{path}: first line must be exactly "# Git Workflow"')
        return 1

    prev = 0
    for lineno, line in enumerate(lines, 1):
        m = re.match(r"^(#+) ", line)
        if not m:
            continue
        level = len(m.group(1))
        if level > prev + 1:
            print(f"{path}:{lineno}: heading level skips (#{m.group(1)} after h{prev})")
            return 1
        prev = level

    h2 = re.findall(r"^## (.+)$", "\n".join(lines), re.M)
    if h2 != REQUIRED_WORKFLOW_H2:
        print(f"{path}: required level-2 headings are missing or out of order")
        print("expected:", REQUIRED_WORKFLOW_H2)
        print("actual:  ", h2)
        return 1

    for label in METADATA_ROWS:
        if metadata_value(lines, label) is None:
            print(f'{path}: metadata table missing row "| {label} |"')
            return 1
    status = metadata_value(lines, "Status")
    if status != "active":
        print(f'{path}: Status must be "active", found {status!r}')
        return 1
    version = metadata_value(lines, "Version")
    if not SEMVER.match(version):
        print(f"{path}: Version must be semver (X.Y.Z), found {version!r}")
        return 1
    amended = metadata_value(lines, "Last amended")
    if not DATE.match(amended):
        print(f"{path}: Last amended must be YYYY-MM-DD, found {amended!r}")
        return 1

    print(f"{path}: workflow guide structure OK ({len(h2)} sections)")
    return 0


def check(path):
    text = open(path, encoding="utf-8").read()

    h1 = re.findall(r"^# (.+)$", text, re.M)
    if len(h1) != 1:
        print(
            f"{path}: h1-count: keep exactly one level-1 heading "
            f"for the repository guide, found {len(h1)}"
        )
        return 1

    h2 = re.findall(r"^## (.+)$", text, re.M)
    if h2 != REQUIRED_H2:
        print(
            f"{path}: h2-list: the managed standard block must contribute exactly "
            f"one level-2 heading 'Agent Operating Guidelines'; "
            f"add no local level-2 headings"
        )
        print("expected:", REQUIRED_H2)
        print("actual:  ", h2)
        return 1

    h3 = re.findall(r"^### (.+)$", text, re.M)
    if h3 != REQUIRED_H3:
        print(
            f"{path}: h3-list: required level-3 standard sections are missing or "
            f"out of order; restore the pinned standard section order"
        )
        print("expected:", REQUIRED_H3)
        print("actual:  ", h3)
        return 1

    ids = CLAUSE_ID.findall(text)
    duplicates = sorted({clause_id for clause_id in ids if ids.count(clause_id) > 1})
    if duplicates:
        print(
            f"{path}: clause-duplicate: remove or renumber the duplicated clause "
            f"IDs: {', '.join(duplicates)}"
        )
        return 1

    for area in CLAUSE_AREAS:
        if not any(clause_id.startswith(area + "-") for clause_id in ids):
            print(
                f"{path}: clause-area: standard area {area} has no clauses; "
                f"restore the pinned standard block"
            )
            return 1

    print(f"{path}: {len(ids)} unique clause IDs across all areas")
    return 0


def check_schema_copies():
    missing = [path for path in SCHEMA_COPIES if not path.is_file()]
    if missing:
        for path in missing:
            print(
                f"{path}: schema-missing: restore the vendored "
                f"exception-ledger schema copy"
            )
        return 1
    first, second = SCHEMA_COPIES
    if first.read_bytes() != second.read_bytes():
        print(
            f"{first}: schema-drift: schema copies differ; copy {first} to "
            f"{second} so validation paths agree"
        )
        return 1
    print(f"{first}: schema copies identical ({second})")
    return 0


if __name__ == "__main__":
    targets = sys.argv[1:] or ["AGENTS.md"]
    rc = check_schema_copies()
    for target in targets:
        if target.endswith("workflows/git/workflow.md"):
            rc |= check_workflow(target)
        else:
            rc |= check(target)
    sys.exit(rc)
