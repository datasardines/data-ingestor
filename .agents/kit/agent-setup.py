#!/usr/bin/env python3
import argparse
import hashlib
import io
import json
import os
import posixpath
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import zlib
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_SOURCE = "https://github.com/datasardines/agents.git"
REPO_BLOB_BASE = "https://github.com/datasardines/agents/blob"
SEMVER_RE = re.compile(r"^([0-9]+)\.([0-9]+)\.([0-9]+)$")
REF_RE = re.compile(r"^v([0-9]+)\.([0-9]+)\.([0-9]+)$")
TO_RE = re.compile(r"^v?([0-9]+)\.([0-9]+)\.([0-9]+)$")
COMMIT_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PATH_RE = re.compile(r"^[A-Za-z0-9._/-]+$")
CLAUSE_RE = re.compile(r"^- \*\*((?:MAINT|AUTO|SEC|PERF|DOCS|VCS|ENF)-[0-9]{2})\*\* \(([^)]+)\): (.*)$")
BEGIN_RE = re.compile(r"^<!-- BEGIN datasardines:standard v([0-9]+\.[0-9]+\.[0-9]+) -->$")
END_LINE = "<!-- END datasardines:standard -->"
END_RE = re.compile(r"^<!-- END datasardines:standard -->$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*([^)\s]+)(?:\s+[\"'][^)]*[\"'])?\s*\)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")

DEFAULT_MANIFEST = {
    "schema_version": 1,
    "kit_files": ["manifest.json", "agent-setup.sh", "agent-setup.py"],
    "templates": ["templates/root-agents.md.tmpl", "templates/addendum.md.tmpl"],
    "prompts": [
        {"source": "prompts/agents.init.md", "target": ".kilo/commands/agents.init.md"},
        {"source": "prompts/agents.addendum.md", "target": ".kilo/commands/agents.addendum.md"},
        {"source": "prompts/agents.verify.md", "target": ".kilo/commands/agents.verify.md"},
    ],
    "install_files": [
        {"source": "scripts/agent-git-setup.sh", "target": "scripts/agent-git-setup.sh", "strategy": "exact"},
        {"source": "scripts/gh_token.py", "target": "scripts/gh_token.py", "strategy": "exact"},
        {"source": ".env.example", "target": ".env.example", "strategy": "augment"},
    ],
    "linked_files": [
        "workflows/git/workflow.md",
        ".exceptions/README.md",
        "specs/001-agent-operating-guidelines/contracts/exception-ledger.schema.json",
    ],
    "context_budget_bytes": 32768,
}

PIN_KEYS = {
    "schema_version",
    "mode",
    "standard_version",
    "ref",
    "commit",
    "standard_sha256",
    "kit_version",
}
MANIFEST_KEYS = {
    "schema_version",
    "kit_files",
    "templates",
    "prompts",
    "install_files",
    "linked_files",
    "context_budget_bytes",
}
INSTALL_STRATEGIES = {"exact", "augment"}
FORBIDDEN_INSTALL_TARGET_PREFIXES = (".agents/kit/", ".kilo/commands/")
RELEASE_MANIFEST_KEYS = {
    "schema_version",
    "version",
    "ref",
    "commit",
    "files",
    "bundle_file",
    "bundle_sha256",
}


class OperationalError(Exception):
    pass


class ReleaseFileError(Exception):
    pass


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def parse_semver(value):
    if not isinstance(value, str):
        return None
    match = SEMVER_RE.match(value)
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def safe_rel_path(value):
    if not isinstance(value, str) or not value:
        return False
    if value.startswith("/") or "\\" in value:
        return False
    if not PATH_RE.match(value):
        return False
    return all(part not in ("", ".", "..") for part in value.split("/"))


def metadata_value(text, label):
    prefix = f"| {label} |"
    for line in text.splitlines():
        if line.startswith(prefix):
            cells = [cell.strip() for cell in line.split("|")]
            if len(cells) > 2:
                return cells[2]
    return None


def validate_kit_manifest(obj):
    if not isinstance(obj, dict):
        return "manifest must be a JSON object"
    if set(obj) != MANIFEST_KEYS:
        return "manifest must contain exactly the kit manifest fields"
    if not is_int(obj["schema_version"]) or obj["schema_version"] != 1:
        return "schema_version must be 1"
    for field in ("kit_files", "templates", "linked_files"):
        value = obj[field]
        if not isinstance(value, list) or not all(isinstance(item, str) and safe_rel_path(item) for item in value):
            return f"{field} must be a list of safe relative paths"
    if not isinstance(obj["context_budget_bytes"], int) or isinstance(obj["context_budget_bytes"], bool) or obj["context_budget_bytes"] <= 0:
        return "context_budget_bytes must be a positive integer"
    prompts = obj["prompts"]
    if not isinstance(prompts, list):
        return "prompts must be a list"
    for prompt in prompts:
        if not isinstance(prompt, dict) or set(prompt) != {"source", "target"}:
            return "each prompt must declare source and target"
        if not safe_rel_path(prompt["source"]):
            return "prompt source must be a safe relative path"
        if not safe_rel_path(prompt["target"]) or not prompt["target"].startswith(".kilo/commands/"):
            return "prompt target must stay under .kilo/commands/"
    prompt_targets = {prompt["target"] for prompt in prompts}
    install_files = obj["install_files"]
    if not isinstance(install_files, list) or not install_files:
        return "install_files must be a non-empty list"
    seen_sources = set()
    seen_targets = set()
    for entry in install_files:
        if not isinstance(entry, dict) or set(entry) != {"source", "target", "strategy"}:
            return "each install_files entry must declare source, target, and strategy"
        if not safe_rel_path(entry["source"]):
            return "install file source must be a safe relative path"
        if not safe_rel_path(entry["target"]):
            return "install file target must be a safe relative path"
        if posixpath.normpath(entry["target"]) != entry["target"]:
            return "install file target must be a normalized relative path"
        if entry["target"].startswith(FORBIDDEN_INSTALL_TARGET_PREFIXES):
            return "install file target must not point inside .agents/kit/ or .kilo/commands/"
        if entry["target"] in prompt_targets:
            return "install file target must not collide with a prompt target"
        if entry["strategy"] not in INSTALL_STRATEGIES:
            return "install file strategy must be exact or augment"
        if entry["source"] in seen_sources:
            return "install file sources must be unique"
        if entry["target"] in seen_targets:
            return "install file targets must be unique"
        seen_sources.add(entry["source"])
        seen_targets.add(entry["target"])
    return None


def validate_pin(obj):
    if not isinstance(obj, dict):
        return "pin must be a JSON object"
    if set(obj) != PIN_KEYS:
        return "pin must contain exactly the schema fields"
    if not is_int(obj["schema_version"]) or obj["schema_version"] != 1:
        return "schema_version must be 1"
    if obj["mode"] != "vendored-managed-block":
        return "mode must be vendored-managed-block"
    for field in ("standard_version", "kit_version"):
        if not isinstance(obj[field], str) or not SEMVER_RE.match(obj[field]):
            return f"{field} must be X.Y.Z"
    if not isinstance(obj["ref"], str) or not REF_RE.match(obj["ref"]):
        return "ref must be vX.Y.Z"
    if not isinstance(obj["commit"], str) or not COMMIT_RE.match(obj["commit"]):
        return "commit must be 40 or 64 lowercase hex characters"
    if not isinstance(obj["standard_sha256"], str) or not SHA256_RE.match(obj["standard_sha256"]):
        return "standard_sha256 must be 64 lowercase hex characters"
    return None


def validate_release_manifest(obj):
    if not isinstance(obj, dict):
        return "release manifest must be a JSON object"
    if set(obj) != RELEASE_MANIFEST_KEYS:
        return "release manifest must contain exactly the schema fields"
    if not is_int(obj["schema_version"]) or obj["schema_version"] != 1:
        return "schema_version must be 1"
    if not isinstance(obj["version"], str) or not SEMVER_RE.match(obj["version"]):
        return "version must be X.Y.Z"
    if obj["ref"] != f"v{obj['version']}":
        return "ref must be v<version>"
    if not isinstance(obj["commit"], str) or not COMMIT_RE.match(obj["commit"]):
        return "commit must be 40 or 64 lowercase hex characters"
    files = obj["files"]
    if not isinstance(files, dict) or not files:
        return "files must be a non-empty object"
    for rel, digest in files.items():
        if not safe_rel_path(rel) or rel == "manifest.json":
            return "files keys must be safe relative paths excluding manifest.json"
        if not isinstance(digest, str) or not SHA256_RE.match(digest):
            return "files values must be SHA-256 hex strings"
    expected_bundle = f"datasardines-agents-kit-v{obj['version']}.tar.gz"
    if obj["bundle_file"] != expected_bundle:
        return f"bundle_file must be {expected_bundle}"
    if not isinstance(obj["bundle_sha256"], str) or not SHA256_RE.match(obj["bundle_sha256"]):
        return "bundle_sha256 must be a SHA-256 hex string"
    return None


def load_kit_manifest_file(path):
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise OperationalError(f"cannot read kit manifest {path.name}: {exc}") from exc
    error = validate_kit_manifest(obj)
    if error:
        raise OperationalError(f"invalid kit manifest {path.name}: {error}")
    return obj


def baseline_manifest():
    return json.loads(json.dumps(DEFAULT_MANIFEST))


def load_installed_manifest(repo):
    path = repo / ".agents" / "kit" / "manifest.json"
    baseline = baseline_manifest()
    if not path.exists():
        return baseline, []
    if path.is_symlink() or not path.is_file():
        return baseline, [
            ".agents/kit/manifest.json:manifest-invalid: manifest must be a regular file; restore it from the release bundle or re-run init"
        ]
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return baseline, [
            f".agents/kit/manifest.json:manifest-invalid: manifest is not valid JSON ({exc.__class__.__name__}); restore it from the release bundle or re-run init"
        ]
    error = validate_kit_manifest(obj)
    if error:
        return baseline, [
            f".agents/kit/manifest.json:manifest-invalid: {error}; restore it from the release bundle or re-run init"
        ]
    if obj != baseline:
        return baseline, [
            ".agents/kit/manifest.json:manifest-invalid: manifest differs from the kit baseline; restore it from the release bundle or re-run init"
        ]
    return obj, []


def run_git(repo, args, allow_failure=False):
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0 and not allow_failure:
        detail = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "git command failed"
        raise OperationalError(f"git {' '.join(args)} failed: {detail}")
    return result


def atomic_write(path, data, mode):
    if path.is_file():
        current = path.read_bytes()
        if current == data:
            if (path.stat().st_mode & 0o777) != mode:
                os.chmod(path, mode)
            return False
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".agent-setup-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_name, mode)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return True


def json_bytes(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode("utf-8")


def rewrite_canonical_links(text, ref, linked_files):
    linked = set(linked_files)

    def replace(match):
        target = match.group(1)
        if SCHEME_RE.match(target) or target.startswith("#"):
            return match.group(0)
        path_part, separator, fragment = target.partition("#")
        key = path_part[2:] if path_part.startswith("./") else path_part
        if key not in linked:
            return match.group(0)
        rewritten = f"{REPO_BLOB_BASE}/{ref}/{key}"
        if separator and fragment:
            rewritten = f"{rewritten}#{fragment}"
        return match.group(0).replace(f"]({target}", f"]({rewritten}", 1)

    return LINK_RE.sub(replace, text)


def render_payload(standard_text, version, ref, kit_manifest):
    text = standard_text.replace("\r\n", "\n").replace("\r", "\n")
    out_lines = []
    in_fence = False
    replaced_title = False
    for line in text.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if not in_fence:
            if not replaced_title and line.startswith("# "):
                out_lines.append("## Agent Operating Guidelines")
                replaced_title = True
                continue
            if re.match(r"^#{2,6} ", line):
                out_lines.append("#" + line)
                continue
        out_lines.append(line)
    if not replaced_title:
        raise OperationalError("canonical AGENTS.md is missing its H1 title")
    rendered = "\n".join(out_lines).rstrip("\n") + "\n"
    rendered = rewrite_canonical_links(rendered, ref, kit_manifest["linked_files"])
    return (rendered.rstrip("\n") + "\n").encode("utf-8")


def render_block(payload, ref):
    begin = f"<!-- BEGIN datasardines:standard {ref} -->\n".encode("utf-8")
    end = f"{END_LINE}\n".encode("utf-8")
    return begin + payload + end


def render_root_template(template_text, product_name, version, ref, block):
    for token in ("{{PRODUCT_NAME}}", "{{STANDARD_VERSION}}", "{{REF}}", "{{MANAGED_BLOCK}}"):
        if token not in template_text:
            raise OperationalError(f"root template is missing token {token}")
    rendered = template_text
    rendered = rendered.replace("{{PRODUCT_NAME}}", product_name)
    rendered = rendered.replace("{{STANDARD_VERSION}}", version)
    rendered = rendered.replace("{{REF}}", ref)
    rendered = rendered.replace("{{MANAGED_BLOCK}}", block.decode("utf-8"))
    return rendered.encode("utf-8")


def build_pin(version, ref, commit, payload_hash):
    return {
        "schema_version": 1,
        "mode": "vendored-managed-block",
        "standard_version": version,
        "ref": ref,
        "commit": commit,
        "standard_sha256": payload_hash,
        "kit_version": version,
    }


def analyze_markers(data):
    lines = data.split(b"\n")
    begins = []
    ends = []
    malformed = []
    in_fence = False
    for index, raw in enumerate(lines):
        line = raw.decode("utf-8", errors="replace")
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        begin_match = BEGIN_RE.match(line)
        if begin_match:
            begins.append((index, begin_match.group(1)))
        elif END_RE.match(line):
            ends.append(index)
        elif stripped.startswith("<!--") and "datasardines:standard" in stripped:
            malformed.append(index)
    if malformed:
        return {
            "error": (
                "marker-missing",
                "malformed datasardines marker line; restore the exact marker lines or re-run init/upgrade",
            )
        }
    if not begins and not ends:
        return {
            "error": (
                "marker-missing",
                "managed block markers are missing; restore both marker lines or run init",
            )
        }
    if len(begins) == 0 or len(ends) == 0:
        return {
            "error": (
                "marker-missing",
                "one managed block marker line is missing; restore both exact marker lines",
            )
        }
    if len(begins) > 1 or len(ends) > 1:
        return {
            "error": (
                "marker-duplicate",
                "managed block markers must appear exactly once; remove duplicated marker lines",
            )
        }
    begin_index, begin_version = begins[0]
    end_index = ends[0]
    if begin_index >= end_index:
        return {
            "error": (
                "marker-order",
                "begin marker must precede end marker; restore marker order",
            )
        }
    starts = []
    position = 0
    for line in lines:
        starts.append(position)
        position += len(line) + 1
    end_line_start = starts[end_index]
    end_line_end = end_line_start + len(lines[end_index])
    has_newline = end_line_end < len(data) and data[end_line_end:end_line_end + 1] == b"\n"
    payload = data[starts[begin_index] + len(lines[begin_index]) + 1:end_line_start]
    return {
        "error": None,
        "begin_index": begin_index,
        "end_index": end_index,
        "begin_version": begin_version,
        "payload": payload,
        "region_start": starts[begin_index],
        "region_end": end_line_end + (1 if has_newline else 0),
    }


IDENTITY_BEGIN = b"# BEGIN datasardines:agent-publishing-identity"
IDENTITY_END = b"# END datasardines:agent-publishing-identity"
IDENTITY_MARKER = b"datasardines:agent-publishing-identity"
ENV_KEY_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)=")


def file_mode_for(path_rel):
    return 0o755 if path_rel.endswith((".sh", ".py")) else 0o644


def env_key_entries(data):
    entries = []
    for raw in data.split(b"\n"):
        line = raw.rstrip(b"\r")
        try:
            text = line.decode("utf-8")
        except UnicodeDecodeError:
            continue
        match = ENV_KEY_RE.match(text)
        if match:
            entries.append((match.group(1), line))
    return entries


def identity_block_body(key_lines):
    if not key_lines:
        return b""
    return b"\n".join(key_lines) + b"\n"


def build_identity_block(key_lines):
    return b"\n".join([IDENTITY_BEGIN, *key_lines, IDENTITY_END]) + b"\n"


def identity_marker_info(data):
    lines = data.split(b"\n")
    starts = []
    position = 0
    for line in lines:
        starts.append(position)
        position += len(line) + 1
    begins = []
    ends = []
    malformed = False
    for index, raw in enumerate(lines):
        line = raw.rstrip(b"\r")
        if line == IDENTITY_BEGIN:
            begins.append(index)
        elif line == IDENTITY_END:
            ends.append(index)
        elif IDENTITY_MARKER in line:
            malformed = True
    if malformed or len(begins) > 1 or len(ends) > 1 or (begins and not ends) or (ends and not begins):
        return {"state": "invalid"}
    if not begins and not ends:
        return {"state": "absent"}
    begin_index = begins[0]
    end_index = ends[0]
    if begin_index >= end_index:
        return {"state": "invalid"}
    begin_line_end = starts[begin_index] + len(lines[begin_index])
    if begin_line_end >= len(data) or data[begin_line_end:begin_line_end + 1] != b"\n":
        return {"state": "invalid"}
    end_line_end = starts[end_index] + len(lines[end_index])
    has_end_newline = end_line_end < len(data) and data[end_line_end:end_line_end + 1] == b"\n"
    return {
        "state": "valid",
        "begin_index": begin_index,
        "end_index": end_index,
        "region_start": starts[begin_index],
        "region_end": end_line_end + (1 if has_end_newline else 0),
        "body": data[begin_line_end + 1:starts[end_index]],
    }


def augment_expected_lines(source_data, target_data, info):
    source_entries = env_key_entries(source_data)
    if info["state"] == "valid":
        outside = target_data[:info["region_start"]] + target_data[info["region_end"]:]
        outside_keys = {key for key, _ in env_key_entries(outside)}
        return [line for key, line in source_entries if key not in outside_keys]
    return [line for _, line in source_entries]


def slugify_heading(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", "-", text)


def heading_anchors(text):
    anchors = set()
    counts = {}
    in_fence = False
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if not match:
            continue
        base = slugify_heading(match.group(1))
        count = counts.get(base, 0)
        counts[base] = count + 1
        anchors.add(base if count == 0 else f"{base}-{count}")
    return anchors


def check_links(text, repo_root):
    findings = []
    anchors = heading_anchors(text)
    in_fence = False
    seen = set()
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        masked = re.sub(r"`+[^`]*`+", lambda match: " " * len(match.group(0)), line)
        for match in LINK_RE.finditer(masked):
            target = match.group(1)
            if target in seen:
                continue
            seen.add(target)
            if target.startswith("#"):
                fragment = target[1:]
                if not fragment or fragment not in anchors:
                    findings.append(
                        f"AGENTS.md:anchor-broken: fragment '{target}' matches no heading anchor; fix the fragment or heading"
                    )
                continue
            if SCHEME_RE.match(target) or target.startswith("//"):
                continue
            path_part, _, fragment = target.partition("#")
            if not path_part:
                continue
            candidate = repo_root / path_part
            try:
                resolved = candidate.resolve()
                resolved.relative_to(repo_root.resolve())
            except (OSError, ValueError):
                findings.append(
                    f"AGENTS.md:link-broken: relative link '{target}' escapes the repository; fix the link target"
                )
                continue
            if not candidate.exists():
                findings.append(
                    f"AGENTS.md:link-broken: relative link '{target}' does not resolve to a repository file; create the file or fix the link"
                )
                continue
            if fragment and candidate.is_file() and candidate.suffix.lower() == ".md":
                try:
                    target_text = candidate.read_text(encoding="utf-8")
                except OSError:
                    target_text = ""
                if heading_anchors(target_text) and fragment not in heading_anchors(target_text):
                    findings.append(
                        f"AGENTS.md:anchor-broken: fragment '{target}' matches no heading anchor in {path_part}; fix the fragment or heading"
                    )
    return findings


def extract_clauses(text):
    clauses = {}
    for line in text.splitlines():
        match = CLAUSE_RE.match(line.strip())
        if match:
            clauses[match.group(1)] = {
                "id": match.group(1),
                "level": match.group(2),
                "text": match.group(3).strip(),
            }
    return clauses


def normalized_clause(clause):
    text = re.sub(r"https://github\.com/datasardines/agents/blob/v[0-9]+\.[0-9]+\.[0-9]+/", "", clause["text"])
    return (clause["level"], " ".join(text.split()))


def clause_diff(old_clauses, new_clauses):
    added = [new_clauses[clause_id] for clause_id in sorted(new_clauses) if clause_id not in old_clauses]
    removed = [old_clauses[clause_id] for clause_id in sorted(old_clauses) if clause_id not in new_clauses]
    changed = []
    for clause_id in sorted(set(old_clauses) & set(new_clauses)):
        old_clause = old_clauses[clause_id]
        new_clause = new_clauses[clause_id]
        if normalized_clause(old_clause) != normalized_clause(new_clause):
            changed.append({"id": clause_id, "old": old_clause, "new": new_clause})
    return {"added": added, "removed": removed, "changed": changed}


def format_clause_lines(clauses):
    if not clauses:
        return ["  - None"]
    return [f"  - **{clause['id']}** ({clause['level']}): {clause['text']}" for clause in clauses]


def format_changed_lines(changed):
    if not changed:
        return ["  - None"]
    lines = []
    for item in changed:
        old_clause = item["old"]
        new_clause = item["new"]
        lines.append(
            f"  - {item['id']}: ({old_clause['level']}) {old_clause['text']} -> ({new_clause['level']}) {new_clause['text']}"
        )
    return lines


def format_diff(diff, from_ref, to_ref):
    lines = [f"Clause changes from {from_ref} to {to_ref}:"]
    lines.append("Added:")
    lines.extend(format_clause_lines(diff["added"]))
    lines.append("Removed:")
    lines.extend(format_clause_lines(diff["removed"]))
    lines.append("Changed:")
    lines.extend(format_changed_lines(diff["changed"]))
    return lines


def validate_source_kit_files(kit_dir, kit_manifest):
    for rel in kit_manifest["kit_files"] + kit_manifest["templates"]:
        path = kit_dir / rel
        if not path.is_file():
            raise OperationalError(f"kit source file is missing: kit/{rel}")
    for prompt in kit_manifest["prompts"]:
        path = kit_dir / prompt["source"]
        if not path.is_file():
            raise OperationalError(f"kit prompt source is missing: kit/{prompt['source']}")
    source_root = kit_dir.parent
    for entry in kit_manifest["install_files"]:
        rel = entry["source"]
        reject_symlink_components(source_root, rel)
        path = source_root / rel
        try:
            path.resolve().relative_to(source_root.resolve())
        except (OSError, ValueError) as exc:
            raise ReleaseFileError(
                f"{rel}:release-file-invalid: path must stay inside the repository root"
            ) from exc
        if path.is_symlink() or not path.is_file():
            raise OperationalError(f"install source file is missing: {rel}")


def resolve_init_source():
    source_root = SCRIPT_DIR.parent
    bundle_manifest_path = source_root / "manifest.json"
    if bundle_manifest_path.is_file() and not bundle_manifest_path.is_symlink():
        try:
            manifest_obj = json.loads(bundle_manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise OperationalError(f"release manifest cannot be read: {exc}") from exc
        error = validate_release_manifest(manifest_obj)
        if error:
            raise OperationalError(f"release manifest is invalid: {error}")
        for rel, digest in manifest_obj["files"].items():
            path = source_root / rel
            if path.is_symlink() or not path.is_file():
                raise OperationalError(f"release bundle file is missing: {rel}")
            if sha256_hex(path.read_bytes()) != digest:
                raise OperationalError(f"release bundle file hash mismatch: {rel}")
        if "AGENTS.md" not in manifest_obj["files"]:
            raise OperationalError("release bundle manifest does not list AGENTS.md")
        agents_text = (source_root / "AGENTS.md").read_text(encoding="utf-8")
        version = metadata_value(agents_text, "Version")
        if version != manifest_obj["version"]:
            raise OperationalError(
                f"release manifest version {manifest_obj['version']} does not match AGENTS.md Version {version}"
            )
        kit_manifest = load_kit_manifest_file(source_root / "kit" / "manifest.json")
        for entry in kit_manifest["install_files"]:
            if entry["source"] not in manifest_obj["files"]:
                raise OperationalError(
                    f"release bundle manifest does not list install source: {entry['source']}"
                )
        validate_source_kit_files(source_root / "kit", kit_manifest)
        return {
            "root": source_root,
            "version": version,
            "ref": manifest_obj["ref"],
            "commit": manifest_obj["commit"],
            "kit_manifest": kit_manifest,
        }
    if (source_root / ".git").exists():
        describe = run_git(source_root, ["describe", "--tags", "--exact-match", "HEAD"], allow_failure=True)
        if describe.returncode != 0:
            raise OperationalError(
                "canonical checkout is not at an exact release tag; check out a vX.Y.Z tag or use a release bundle"
            )
        tag = describe.stdout.strip()
        match = REF_RE.match(tag)
        if not match:
            raise OperationalError(f"canonical checkout tag {tag!r} is not a vX.Y.Z release tag")
        if not (source_root / "AGENTS.md").is_file():
            raise OperationalError("canonical checkout is missing AGENTS.md")
        agents_text = (source_root / "AGENTS.md").read_text(encoding="utf-8")
        version = metadata_value(agents_text, "Version")
        tag_version = tag[1:]
        if version != tag_version:
            raise OperationalError(f"release tag {tag} does not match AGENTS.md Version {version}")
        kit_manifest = load_kit_manifest_file(source_root / "kit" / "manifest.json")
        validate_source_kit_files(source_root / "kit", kit_manifest)
        status = run_git(
            source_root,
            [
                "status",
                "--porcelain",
                "--",
                "AGENTS.md",
                "kit",
                *[entry["source"] for entry in kit_manifest["install_files"]],
            ],
        )
        if status.stdout.strip():
            raise OperationalError(
                "tagged canonical checkout has uncommitted changes in kit install inputs; commit them or use a clean checkout"
            )
        commit = run_git(source_root, ["rev-parse", "HEAD"]).stdout.strip()
        if not COMMIT_RE.match(commit):
            raise OperationalError("canonical checkout HEAD is not a full commit SHA")
        return {
            "root": source_root,
            "version": version,
            "ref": tag,
            "commit": commit,
            "kit_manifest": kit_manifest,
        }
    raise OperationalError(
        "init requires a published release bundle (manifest.json at the source root) or a tagged canonical checkout; the installed consumer kit does not support init"
    )


def cmd_init(args):
    source = resolve_init_source()
    if args.repo is not None:
        repo = Path(args.repo).resolve()
    else:
        repo = Path.cwd().resolve()
        if repo == source["root"].resolve():
            print("agent-setup: init requires --repo when run from the kit source root", file=sys.stderr)
            return 2
    if not repo.is_dir():
        print(f"agent-setup: target repository directory does not exist: {args.repo}", file=sys.stderr)
        return 2
    product_name = args.name if args.name is not None else repo.name
    product_name = " ".join(product_name.split()) or repo.name
    version = source["version"]
    ref = source["ref"]
    commit = source["commit"]
    kit_manifest = source["kit_manifest"]
    kit_dir = source["root"] / "kit"
    standard_text = (source["root"] / "AGENTS.md").read_text(encoding="utf-8")
    payload = render_payload(standard_text, version, ref, kit_manifest)
    payload_hash = sha256_hex(payload)
    block = render_block(payload, ref)
    pin = build_pin(version, ref, commit, payload_hash)
    pin_bytes = json_bytes(pin)
    template_text = (kit_dir / "templates" / "root-agents.md.tmpl").read_text(encoding="utf-8")
    fresh_agents = render_root_template(template_text, product_name, version, ref, block)

    agents_path = repo / "AGENTS.md"
    pin_path = repo / ".agents" / "standard.json"
    existing_agents = agents_path.read_bytes() if agents_path.is_file() else None
    findings = []

    if existing_agents is not None:
        info = analyze_markers(existing_agents)
        if info["error"]:
            rule, fix = info["error"]
            if b"datasardines:standard" not in existing_agents:
                findings.append(
                    "AGENTS.md:existing-file-unmarked: root AGENTS.md exists without managed markers; read kit/README.md migration steps, move local content outside the markers in a reviewed change, then re-run init; init refuses to overwrite the file"
                )
            else:
                guidance = "use upgrade for an existing managed block or follow kit/README.md migration steps"
                if rule == "marker-missing" and "malformed" in fix:
                    guidance = "restore exact marker lines or use upgrade; see kit/README.md migration steps"
                findings.append(f"AGENTS.md:{rule}: {fix}; {guidance}")
        else:
            if info["begin_version"] != version:
                findings.append(
                    f"AGENTS.md:marker-version-mismatch: existing managed block is v{info['begin_version']} and source is {ref}; use upgrade --to {ref} --source <source>"
                )
            elif info["payload"] != payload:
                findings.append(
                    "AGENTS.md:block-hash-mismatch: existing managed block differs from the rendered standard; restore it or run upgrade with explicit --accept-tamper"
                )

    if pin_path.exists():
        try:
            state = json.loads(pin_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            findings.append(f".agents/standard.json:state-invalid: pin is not valid JSON ({exc.__class__.__name__}); restore it or run upgrade")
            state = None
        else:
            error = validate_pin(state)
            if error:
                findings.append(f".agents/standard.json:state-invalid: {error}; restore the pin or run upgrade")
            else:
                if state["standard_version"] != version or state["ref"] != ref or state["kit_version"] != version:
                    findings.append(
                        f".agents/standard.json:state-version-mismatch: pin {state['ref']} does not match source {ref}; use upgrade to move the pin"
                    )
                elif state["standard_sha256"] != payload_hash:
                    findings.append(
                        ".agents/standard.json:block-hash-mismatch: pin hash differs from the rendered standard; restore the pin or use upgrade"
                    )

    install_desired = []
    install_reports = []
    source_root = source["root"]
    for entry in kit_manifest["install_files"]:
        source_rel = entry["source"]
        target_rel = entry["target"]
        snapshot_rel = f".agents/kit/{source_rel}"
        source_data = (source_root / source_rel).read_bytes()
        target_path = repo / target_rel
        if entry["strategy"] == "exact":
            if target_path.exists() or target_path.is_symlink():
                if target_path.is_symlink() or not target_path.is_file():
                    findings.append(
                        f"{target_rel}:install-file-diverged: existing path is not a regular file; review and remove it, then re-run init"
                    )
                    continue
                existing = target_path.read_bytes()
                if existing != source_data:
                    findings.append(
                        f"{target_rel}:install-file-diverged: existing file differs from the kit source; review and merge or remove it, then re-run init"
                    )
                    continue
                target_data = existing
            else:
                target_data = source_data
        else:
            if not target_path.exists() and not target_path.is_symlink():
                target_data = source_data
            elif target_path.is_symlink() or not target_path.is_file():
                findings.append(
                    f"{target_rel}:marker-invalid: existing path is not a regular file; review and remove it, then re-run init"
                )
                continue
            else:
                existing = target_path.read_bytes()
                info = identity_marker_info(existing)
                if info["state"] == "invalid":
                    findings.append(
                        f"{target_rel}:marker-invalid: keep exactly one well-formed BEGIN/END datasardines:agent-publishing-identity pair"
                    )
                    continue
                if info["state"] == "valid":
                    expected_lines = augment_expected_lines(source_data, existing, info)
                    target_data = (
                        existing[:info["region_start"]]
                        + build_identity_block(expected_lines)
                        + existing[info["region_end"]:]
                    )
                else:
                    source_entries = env_key_entries(source_data)
                    target_keys = {key for key, _ in env_key_entries(existing)}
                    missing_entries = [(key, line) for key, line in source_entries if key not in target_keys]
                    if not missing_entries:
                        target_data = existing
                    else:
                        block = build_identity_block([line for _, line in missing_entries])
                        separator = b"" if not existing or existing.endswith(b"\n") else b"\n"
                        target_data = existing + separator + block
                        install_reports.append(
                            f"Appended identity keys to {target_rel}: {', '.join(key for key, _ in missing_entries)}"
                        )
        install_desired.append((snapshot_rel, source_data, file_mode_for(source_rel)))
        install_desired.append((target_rel, target_data, file_mode_for(target_rel)))

    if findings:
        for finding in findings:
            print(finding)
        return 1

    desired = []
    desired.append(("AGENTS.md", existing_agents if existing_agents is not None else fresh_agents, 0o644))
    desired.append((".agents/standard.json", pin_bytes, 0o644))
    for rel in kit_manifest["kit_files"]:
        data = (kit_dir / rel).read_bytes()
        mode = 0o755 if rel in ("agent-setup.sh", "agent-setup.py") else 0o644
        desired.append((f".agents/kit/{rel}", data, mode))
    for rel in kit_manifest["templates"]:
        data = (kit_dir / rel).read_bytes()
        desired.append((f".agents/kit/{rel}", data, 0o644))
    for prompt in kit_manifest["prompts"]:
        data = (kit_dir / prompt["source"]).read_bytes()
        desired.append((prompt["target"], data, 0o644))
    desired.extend(install_desired)

    for rel, data, mode in desired:
        atomic_write(repo / rel, data, mode)

    agents_out = desired[0][1]
    budget = kit_manifest["context_budget_bytes"]
    headroom = budget - len(agents_out)
    print("Installed paths:")
    for rel, _, _ in sorted(desired, key=lambda item: item[0]):
        print(f"  {rel}")
    for report in install_reports:
        print(report)
    print(f"Pinned standard v{version} ({ref}, commit {commit}).")
    print(f"Context headroom: {headroom} bytes of {budget}.")
    print("Next: run /agents.init to replace template placeholders from repository evidence.")
    print(
        f"Codex guidance: project_doc_max_bytes defaults to {budget}; keep local content within the headroom or move detail to agents-addendum.md; record an approved exception before raising the limit."
    )
    if headroom < 1024:
        print("Note: AGENTS.md headroom is below 1024 bytes; move local detail to agents-addendum.md or trim local content.")
    return 0


def cmd_check(args):
    repo = Path(args.repo).resolve() if args.repo is not None else Path.cwd().resolve()
    if not repo.is_dir():
        print(f"agent-setup: target repository directory does not exist: {args.repo}", file=sys.stderr)
        return 2
    manifest, manifest_findings = load_installed_manifest(repo)
    findings = list(manifest_findings)
    state = None
    pin_path = repo / ".agents" / "standard.json"
    if not pin_path.exists():
        findings.append(".agents/standard.json:state-missing: run init to create the pin")
    else:
        try:
            candidate = json.loads(pin_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            findings.append(
                f".agents/standard.json:state-invalid: pin is not valid JSON ({exc.__class__.__name__}); restore it or run upgrade"
            )
        else:
            error = validate_pin(candidate)
            if error:
                findings.append(f".agents/standard.json:state-invalid: {error}; restore the pin or run upgrade")
            else:
                state = candidate

    if state is not None:
        if state["standard_version"] != state["kit_version"]:
            findings.append(
                ".agents/standard.json:state-version-mismatch: standard_version and kit_version must name the same released version; restore the pin or run upgrade"
            )
        if state["ref"] != f"v{state['standard_version']}":
            findings.append(
                ".agents/standard.json:ref-version-mismatch: ref must be v<standard_version>; restore the pin or run upgrade"
            )

    agents_path = repo / "AGENTS.md"
    size = None
    headroom = None
    if not agents_path.is_file():
        findings.append("AGENTS.md:marker-missing: root AGENTS.md is missing; create it by running init")
    else:
        data = agents_path.read_bytes()
        size = len(data)
        info = analyze_markers(data)
        if info["error"]:
            rule, fix = info["error"]
            findings.append(f"AGENTS.md:{rule}: {fix}")
        else:
            payload = info["payload"]
            payload_hash = sha256_hex(payload)
            if state is not None:
                if info["begin_version"] != state["standard_version"]:
                    findings.append(
                        "AGENTS.md:marker-version-mismatch: begin marker version does not match the pinned standard_version; restore the marker or run upgrade"
                    )
                if payload_hash != state["standard_sha256"]:
                    findings.append(
                        "AGENTS.md:block-hash-mismatch: managed block hash does not match the pin; restore the block or run upgrade"
                    )
                embedded = metadata_value(payload.decode("utf-8", errors="replace"), "Version")
                if embedded != state["standard_version"]:
                    findings.append(
                        "AGENTS.md:standard-version-mismatch: embedded Version row does not match the pin; restore the block or run upgrade"
                    )
        text = data.decode("utf-8", errors="replace")
        findings.extend(check_links(text, repo))
        budget = manifest["context_budget_bytes"]
        headroom = budget - size
        if size > budget:
            findings.append(
                f"AGENTS.md:context-budget:{size - budget} bytes over {budget}; move local detail to agents-addendum.md or trim local content"
            )

    for rel in manifest["kit_files"] + manifest["templates"]:
        installed = f".agents/kit/{rel}"
        if not (repo / installed).is_file():
            findings.append(
                f"{installed}:kit-file-missing: install the missing kit file from the release bundle or re-run init"
            )
    for prompt in manifest["prompts"]:
        target = prompt["target"]
        if not (repo / target).is_file():
            findings.append(
                f"{target}:prompt-missing: install the missing prompt from the release bundle or re-run init"
            )

    for entry in manifest["install_files"]:
        source_rel = entry["source"]
        target_rel = entry["target"]
        snapshot_rel = f".agents/kit/{source_rel}"
        snapshot_path = repo / snapshot_rel
        target_path = repo / target_rel
        snapshot_exists = snapshot_path.is_file()
        if not snapshot_exists:
            findings.append(
                f"{snapshot_rel}:kit-file-missing: install the missing kit file from the release bundle or re-run init"
            )
        if not target_path.is_file():
            findings.append(
                f"{target_rel}:install-file-missing: install the missing file by re-running kit init or copying the pinned source from {snapshot_rel}"
            )
            continue
        if not snapshot_exists:
            continue
        snapshot_data = snapshot_path.read_bytes()
        target_data = target_path.read_bytes()
        if entry["strategy"] == "exact":
            if target_data != snapshot_data:
                findings.append(
                    f"{target_rel}:install-file-diverged: restore the pinned copy from {snapshot_rel} or review the local change and update the kit"
                )
            continue
        source_entries = env_key_entries(snapshot_data)
        target_keys = {key for key, _ in env_key_entries(target_data)}
        if any(key not in target_keys for key, _ in source_entries):
            findings.append(
                f"{target_rel}:install-file-incomplete: add the missing key lines from {snapshot_rel} (or re-run init to append them)"
            )
        info = identity_marker_info(target_data)
        if info["state"] == "invalid":
            findings.append(
                f"{target_rel}:marker-invalid: keep exactly one well-formed BEGIN/END datasardines:agent-publishing-identity pair"
            )
        elif info["state"] == "valid":
            expected_body = identity_block_body(augment_expected_lines(snapshot_data, target_data, info))
            if info["body"] != expected_body:
                findings.append(
                    f"{target_rel}:install-file-diverged: re-run init to refresh the datasardines:agent-publishing-identity block from the pinned source"
                )

    notices = []
    tracked_env = False
    if (repo / ".git").exists():
        try:
            tracked = run_git(repo, ["ls-files", "--error-unmatch", ".env"], allow_failure=True)
        except OSError:
            tracked = None
        if tracked is None:
            findings.append(
                ".env:credentials-check-failed: git is unavailable while .git exists; verify .env is untracked and not committed"
            )
        elif tracked.returncode == 0:
            tracked_env = True
        elif tracked.returncode != 1:
            findings.append(
                f".env:credentials-check-failed: git ls-files exited {tracked.returncode} while checking .env; verify .env is untracked and not committed"
            )
    if tracked_env:
        findings.append(
            ".env:credentials-tracked: remove .env from version control and keep placeholder values only in .env.example"
        )
    elif not (repo / ".env").exists() and not (repo / ".env").is_symlink():
        notices.append(
            ".env:credentials-missing: copy .env.example to .env and fill GH_APP_ID, GH_INSTALLATION_ID, GH_APP_PEM_PATH, and GH_APP_SLUG; keep .env untracked and never commit secrets"
        )

    if findings:
        for finding in findings:
            print(finding)
        for notice in notices:
            print(notice)
        return 1
    if state is None or size is None or headroom is None:
        raise OperationalError("check reached success state without a valid pin or AGENTS.md")
    version = state["standard_version"]
    print(f"AGENTS.md OK: standard v{version}, {size} bytes, {headroom} bytes headroom")
    if headroom < 1024:
        print("Note: AGENTS.md headroom is below 1024 bytes; move local detail to agents-addendum.md or trim local content.")
    for notice in notices:
        print(notice)
    return 0


def replace_managed_region(data, info, new_block):
    return data[: info["region_start"]] + new_block + data[info["region_end"]:]


def cmd_upgrade(args):
    repo = Path(args.repo).resolve() if args.repo is not None else Path.cwd().resolve()
    if not repo.is_dir():
        print(f"agent-setup: target repository directory does not exist: {args.repo}", file=sys.stderr)
        return 2
    target_match = TO_RE.match(args.to)
    if not target_match:
        print("agent-setup: --to must be vX.Y.Z or X.Y.Z", file=sys.stderr)
        return 2
    target_version = target_match.group(1) + "." + target_match.group(2) + "." + target_match.group(3)
    target_ref = f"v{target_version}"

    pin_path = repo / ".agents" / "standard.json"
    if not pin_path.is_file():
        print(".agents/standard.json:state-missing: run init before upgrade")
        return 1
    try:
        state = json.loads(pin_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f".agents/standard.json:state-invalid: pin is not valid JSON ({exc.__class__.__name__}); restore it before upgrading")
        return 1
    error = validate_pin(state)
    if error:
        print(f".agents/standard.json:state-invalid: {error}; restore it before upgrading")
        return 1
    if state["standard_version"] != state["kit_version"] or state["ref"] != f"v{state['standard_version']}":
        print(".agents/standard.json:state-version-mismatch: pin version/ref/kit_version fields are inconsistent; restore the pin before upgrading")
        return 1

    agents_path = repo / "AGENTS.md"
    if not agents_path.is_file():
        print("AGENTS.md:marker-missing: root AGENTS.md is missing; run init before upgrading")
        return 1
    data = agents_path.read_bytes()
    info = analyze_markers(data)
    if info["error"]:
        rule, fix = info["error"]
        print(f"AGENTS.md:{rule}: {fix}")
        return 1

    tamper = []
    payload_hash = sha256_hex(info["payload"])
    if info["begin_version"] != state["standard_version"]:
        tamper.append(
            "AGENTS.md:marker-version-mismatch: begin marker version does not match the pinned standard_version; restore the marker or pass --accept-tamper to replace the block"
        )
    if payload_hash != state["standard_sha256"]:
        tamper.append(
            "AGENTS.md:block-hash-mismatch: managed block hash does not match the pin; restore it or pass --accept-tamper to replace the block"
        )
    embedded = metadata_value(info["payload"].decode("utf-8", errors="replace"), "Version")
    if embedded != state["standard_version"]:
        tamper.append(
            "AGENTS.md:standard-version-mismatch: embedded Version row does not match the pin; restore the block or pass --accept-tamper to replace it"
        )
    if tamper and not args.accept_tamper:
        for finding in tamper:
            print(finding)
        return 1

    pinned_version = state["standard_version"]
    target_semver = parse_semver(target_version)
    pinned_semver = parse_semver(pinned_version)
    if target_semver < pinned_semver:
        print(
            f"AGENTS.md:upgrade-older-version: target {target_ref} is older than pinned v{pinned_version}; upgrades to older releases are not allowed"
        )
        return 1
    if target_semver == pinned_semver and not tamper:
        print(f"Already pinned at v{pinned_version}")
        print("Clause changes: none")
        return 0

    old_clauses = extract_clauses(info["payload"].decode("utf-8", errors="replace"))
    with tempfile.TemporaryDirectory(prefix="agent-setup-upgrade-") as temp_dir:
        clone_dir = Path(temp_dir) / "canonical"
        clone = subprocess.run(
            [
                "git",
                "clone",
                "--quiet",
                "--depth",
                "1",
                "--branch",
                target_ref,
                "--single-branch",
                args.source,
                str(clone_dir),
            ],
            capture_output=True,
            text=True,
        )
        if clone.returncode != 0:
            detail = clone.stderr.strip().splitlines()[-1] if clone.stderr.strip() else "clone failed"
            raise OperationalError(f"cannot fetch target tag {target_ref} from source: {detail}")
        commit = run_git(clone_dir, ["rev-parse", "HEAD"]).stdout.strip()
        if not COMMIT_RE.match(commit):
            raise OperationalError("fetched target commit is not a full commit SHA")
        described = run_git(clone_dir, ["describe", "--tags", "--exact-match", "HEAD"], allow_failure=True)
        if described.returncode != 0 or described.stdout.strip() != target_ref:
            raise OperationalError(f"fetched commit is not tagged {target_ref}")
        target_agents_path = clone_dir / "AGENTS.md"
        if not target_agents_path.is_file():
            raise OperationalError("fetched target is missing AGENTS.md")
        target_text = target_agents_path.read_text(encoding="utf-8")
        target_declared = metadata_value(target_text, "Version")
        if target_declared != target_version:
            raise OperationalError(
                f"target tag {target_ref} declares AGENTS.md Version {target_declared}, expected {target_version}"
            )
        target_kit_manifest = load_kit_manifest_file(clone_dir / "kit" / "manifest.json")
        target_payload = render_payload(target_text, target_version, target_ref, target_kit_manifest)
        target_block = render_block(target_payload, target_ref)
        new_data = replace_managed_region(data, info, target_block)
        new_pin = build_pin(target_version, target_ref, commit, sha256_hex(target_payload))
        new_clauses = extract_clauses(target_payload.decode("utf-8", errors="replace"))
        diff = clause_diff(old_clauses, new_clauses)
        atomic_write(agents_path, new_data, 0o644)
        atomic_write(pin_path, json_bytes(new_pin), 0o644)

    for line in format_diff(diff, f"v{pinned_version}", target_ref):
        print(line)
    if target_semver == pinned_semver:
        print(f"Repaired managed block at v{target_version} ({target_ref}, commit {commit}).")
    else:
        print(f"Pinned standard v{target_version} ({target_ref}, commit {commit}).")
    return 0


def reject_symlink_components(repo_root, rel):
    current = repo_root
    for part in rel.split("/"):
        current = current / part
        if current.is_symlink():
            raise ReleaseFileError(
                f"{rel}:release-file-invalid: symlinks are not allowed in release bundles"
            )


def collect_release_files(repo_root, kit_manifest):
    files = {}

    def add_file(rel):
        if rel in files:
            return
        if not safe_rel_path(rel):
            raise ReleaseFileError(
                f"{rel}:release-file-invalid: path must be a safe relative path inside the repository"
            )
        reject_symlink_components(repo_root, rel)
        path = repo_root / rel
        try:
            path.resolve().relative_to(repo_root.resolve())
        except (OSError, ValueError) as exc:
            raise ReleaseFileError(
                f"{rel}:release-file-invalid: path must stay inside the repository root"
            ) from exc
        if path.is_symlink():
            raise ReleaseFileError(f"{rel}:release-file-invalid: symlinks are not allowed in release bundles")
        if not path.is_file():
            raise ReleaseFileError(f"{rel}:release-file-missing: file is required for the release bundle")
        files[rel] = path.read_bytes()

    add_file("AGENTS.md")
    kit_dir = repo_root / "kit"
    if not kit_dir.is_dir() or kit_dir.is_symlink():
        raise ReleaseFileError("kit:release-file-missing: kit directory is required for the release bundle")
    for dirpath, dirnames, filenames in os.walk(kit_dir, followlinks=False):
        for dirname in list(dirnames):
            candidate = Path(dirpath) / dirname
            if candidate.is_symlink():
                rel = candidate.relative_to(repo_root).as_posix()
                raise ReleaseFileError(
                    f"{rel}:release-file-invalid: symlinks are not allowed in release bundles"
                )
        dirnames[:] = sorted(name for name in dirnames if name != "__pycache__")
        for filename in sorted(filenames):
            candidate = Path(dirpath) / filename
            rel = candidate.relative_to(repo_root).as_posix()
            if candidate.is_symlink():
                raise ReleaseFileError(
                    f"{rel}:release-file-invalid: symlinks are not allowed in release bundles"
                )
            if filename.endswith(".pyc"):
                continue
            if not candidate.is_file():
                raise ReleaseFileError(
                    f"{rel}:release-file-invalid: only regular files are allowed in release bundles"
                )
            add_file(rel)
    for rel in kit_manifest["linked_files"]:
        if not safe_rel_path(rel):
            raise ReleaseFileError(
                f"{rel}:release-file-invalid: linked file must be a safe relative path inside the repository"
            )
        add_file(rel)
    for entry in kit_manifest["install_files"]:
        add_file(entry["source"])
    return files


def deterministic_gzip(data):
    compressor = zlib.compressobj(9, zlib.DEFLATED, -15)
    body = compressor.compress(data) + compressor.flush()
    header = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\xff"
    trailer = struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, len(data) & 0xFFFFFFFF)
    return header + body + trailer


def build_archive(files):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for rel in sorted(files):
            data = files[rel]
            info = tarfile.TarInfo(name=rel)
            info.size = len(data)
            info.mtime = 0
            info.mode = 0o644
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            info.type = tarfile.REGTYPE
            archive.addfile(info, io.BytesIO(data))
    return deterministic_gzip(buffer.getvalue())


def notes_lines(version, ref, commit, bundle_file, previous_ref, diff):
    source_ref = previous_ref if previous_ref and previous_ref != "none" else "none"
    lines = [
        f"# Agent Standards Release {ref}",
        "",
        "| Field | Value |",
        "|-------|-------|",
        f"| Version | {version} |",
        f"| Ref | {ref} |",
        f"| Commit | {commit} |",
        f"| Bundle | {bundle_file} |",
        f"| From | {source_ref} |",
        f"| To | {ref} |",
        "",
        "## Normative Clause Changes",
        "",
        "### Added",
    ]
    lines.extend(format_clause_lines(diff["added"]))
    lines.append("### Removed")
    lines.extend(format_clause_lines(diff["removed"]))
    lines.append("### Changed")
    lines.extend(format_changed_lines(diff["changed"]))
    return lines


def cmd_release_bundle(args):
    repo = Path(args.repo).resolve() if args.repo is not None else Path.cwd().resolve()
    if not repo.is_dir():
        print(f"agent-setup: repository directory does not exist: {args.repo}", file=sys.stderr)
        return 2
    tag_match = REF_RE.match(args.tag)
    if not tag_match:
        print(f"AGENTS.md:version-tag-mismatch: tag {args.tag} must match vX.Y.Z; pass a semantic-version release tag")
        return 1
    version = tag_match.group(1) + "." + tag_match.group(2) + "." + tag_match.group(3)
    agents_path = repo / "AGENTS.md"
    if not agents_path.is_file():
        print("AGENTS.md:version-tag-mismatch: canonical AGENTS.md is missing; run from the canonical repository root")
        return 1
    declared = metadata_value(agents_path.read_text(encoding="utf-8"), "Version")
    if declared != version:
        print(
            f"AGENTS.md:version-tag-mismatch: tag {args.tag} does not match AGENTS.md Version {declared}; update AGENTS.md Version and Last amended in a reviewed change or tag v{declared}"
        )
        return 1
    if not COMMIT_RE.match(args.commit):
        print("AGENTS.md:commit-mismatch: --commit must be a 40- or 64-character lowercase hex SHA; pass the release commit")
        return 1
    if (repo / ".git").exists():
        head = run_git(repo, ["rev-parse", "HEAD"]).stdout.strip()
        if head != args.commit:
            print(f"AGENTS.md:commit-mismatch: --commit {args.commit} does not match HEAD {head}; check out the release commit")
            return 1
    kit_manifest_path = repo / "kit" / "manifest.json"
    try:
        kit_manifest = load_kit_manifest_file(kit_manifest_path)
    except OperationalError as exc:
        print(f"kit/manifest.json:release-file-invalid: {exc}")
        return 1
    try:
        files = collect_release_files(repo, kit_manifest)
    except ReleaseFileError as exc:
        print(str(exc))
        return 1
    if (repo / ".git").exists():
        dirty = run_git(
            repo,
            [
                "status",
                "--porcelain",
                "--",
                "AGENTS.md",
                "kit",
                *kit_manifest["linked_files"],
                *[entry["source"] for entry in kit_manifest["install_files"]],
            ],
        )
        if dirty.stdout.strip():
            print(
                "AGENTS.md:working-tree-dirty: release bundle inputs have uncommitted changes; commit or stash them before building a release bundle"
            )
            return 1

    previous_ref = args.previous_ref or "none"
    old_clauses = {}
    if previous_ref != "none":
        if not re.match(r"^[A-Za-z0-9._/-]+$", previous_ref) or previous_ref.startswith("-"):
            print(f"AGENTS.md:previous-ref-invalid: previous ref {previous_ref!r} is not a safe git ref", file=sys.stderr)
            return 2
        shown = subprocess.run(
            ["git", "-C", str(repo), "show", f"{previous_ref}:AGENTS.md"],
            capture_output=True,
            text=True,
        )
        if shown.returncode != 0:
            print(f"agent-setup: cannot read AGENTS.md at previous ref {previous_ref}", file=sys.stderr)
            return 2
        old_clauses = extract_clauses(shown.stdout)
    new_clauses = extract_clauses(agents_path.read_text(encoding="utf-8"))
    diff = clause_diff(old_clauses, new_clauses)

    bundle_file = f"datasardines-agents-kit-v{version}.tar.gz"
    archive_bytes = build_archive(files)
    file_hashes = {rel: sha256_hex(data) for rel, data in sorted(files.items())}
    manifest_obj = {
        "schema_version": 1,
        "version": version,
        "ref": args.tag,
        "commit": args.commit,
        "files": file_hashes,
        "bundle_file": bundle_file,
        "bundle_sha256": sha256_hex(archive_bytes),
    }
    manifest_bytes = json_bytes(manifest_obj)
    notes_bytes = ("\n".join(notes_lines(version, args.tag, args.commit, bundle_file, previous_ref, diff)) + "\n").encode("utf-8")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    atomic_write(out_dir / "manifest.json", manifest_bytes, 0o644)
    atomic_write(out_dir / bundle_file, archive_bytes, 0o644)
    atomic_write(out_dir / "notes.md", notes_bytes, 0o644)
    print(f"Release bundle {bundle_file} written with manifest.json and notes.md")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="agent-setup")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--repo")
    init_parser.add_argument("--name")
    init_parser.set_defaults(func=cmd_init)

    check_parser = subparsers.add_parser("check")
    check_parser.add_argument("--repo")
    check_parser.set_defaults(func=cmd_check)

    upgrade_parser = subparsers.add_parser("upgrade")
    upgrade_parser.add_argument("--to", required=True)
    upgrade_parser.add_argument("--repo")
    upgrade_parser.add_argument("--source", default=DEFAULT_SOURCE)
    upgrade_parser.add_argument("--accept-tamper", action="store_true")
    upgrade_parser.set_defaults(func=cmd_upgrade)

    bundle_parser = subparsers.add_parser("release-bundle")
    bundle_parser.add_argument("--tag", required=True)
    bundle_parser.add_argument("--commit", required=True)
    bundle_parser.add_argument("--previous-ref")
    bundle_parser.add_argument("--out", required=True)
    bundle_parser.add_argument("--repo")
    bundle_parser.set_defaults(func=cmd_release_bundle)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except OperationalError as exc:
        print(f"agent-setup: {exc}", file=sys.stderr)
        return 2
    except ReleaseFileError as exc:
        print(str(exc))
        return 1
    except OSError as exc:
        print(f"agent-setup: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
