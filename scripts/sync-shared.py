"""Check or refresh generated skill references, agent guidance, and the skill catalog (Python 3.10+)."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONSUMERS = {
    "github-cli.md": ("triage-bug", "triage-cve", "review-pr", "fix-issue", "backport-pr", "implement-feature", "diagnose-ci", "address-review", "add-skill", "update-skill"),
    "evidence.md": ("triage-bug", "triage-cve", "review-pr", "fix-issue", "backport-pr", "implement-feature", "diagnose-ci", "address-review", "migrate-test"),
    "security-handling.md": ("triage-bug", "triage-cve", "review-pr", "fix-issue", "backport-pr", "implement-feature", "diagnose-ci", "address-review"),
    "duplicate-search.md": ("triage-bug", "triage-cve"),
    "ripwire.md": ("triage-bug", "triage-cve", "review-pr", "fix-issue", "implement-feature", "diagnose-ci", "address-review", "migrate-test"),
}


def sync(root: Path, write: bool = False) -> list[str]:
    root = root.resolve()
    errors = []
    copies = {
        Path("shared") / name: [Path("skills") / skill / "references" / name for skill in consumers]
        for name, consumers in CONSUMERS.items()
    }
    copies[Path("AGENTS.md")] = [Path(".github/copilot-instructions.md")]
    for relative, targets in copies.items():
        source = root / relative
        try:
            if not source.resolve().is_relative_to(root):
                raise ValueError("source resolves outside the repository")
            content = source.read_bytes()
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append(f"{source.relative_to(root)}: {exc}")
            continue
        expected = (f"<!-- Generated from {relative.as_posix()}; edit the source and run "
                    "python scripts/sync-shared.py --write. -->\n\n").encode() + content
        for target_path in targets:
            target = root / target_path
            try:
                if not target.resolve().is_relative_to(root):
                    raise ValueError("generated copy resolves outside the repository")
                # Generated files must carry their own portable content.
                if target.is_symlink() or target.parent.is_symlink():
                    raise ValueError("generated copy must not be a symlink")
                if write:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(expected)
                elif not target.is_file() or target.read_bytes() != expected:
                    errors.append(f"{target.relative_to(root)}: missing or stale; "
                                  "run python scripts/sync-shared.py --write")
            except (OSError, ValueError, RuntimeError) as exc:
                errors.append(f"{target.relative_to(root)}: {exc}")
    errors.extend(sync_catalog(root, write))
    return errors


def skill_files(skill: Path) -> list[Path]:
    # Sort by the POSIX string: Path ordering is case-insensitive on Windows.
    return sorted((path for path in skill.rglob("*") if path.is_file() and path.suffix != ".pyc"
                   and not any(part.startswith(".") or part == "__pycache__"
                               for part in path.relative_to(skill).parts)),
                  key=lambda path: path.relative_to(skill).as_posix())


def catalog(skills: Path) -> str:
    """Build the OpenCode HTTP skill catalog; each version is a digest of the skill's files."""
    entries = []
    for skill in sorted(skills.iterdir(), key=lambda path: path.name):
        if not skill.is_dir() or skill.name.startswith(".") or not (skill / "SKILL.md").is_file():
            continue
        if not skill.resolve().is_relative_to(skills.resolve()):
            raise ValueError(f"{skill.name} resolves outside the repository")
        digest = hashlib.sha256()
        files = []
        for path in skill_files(skill):
            if not path.resolve().is_relative_to(skill.resolve()):
                raise ValueError(f"{path.relative_to(skills)} resolves outside the repository")
            relative = path.relative_to(skill).as_posix()
            # Normalize line endings so checkouts with CRLF conversion produce the same version.
            digest.update(relative.encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
            files.append(relative)
        entries.append({"name": skill.name, "version": digest.hexdigest()[:12], "files": files})
    return json.dumps({"skills": entries}, indent=2) + "\n"


def sync_catalog(root: Path, write: bool) -> list[str]:
    skills = root / "skills"
    target = skills / "index.json"
    try:
        if not skills.is_dir():
            return []
        if not skills.resolve().is_relative_to(root) or not target.resolve().is_relative_to(root):
            raise ValueError("catalog resolves outside the repository")
        if target.is_symlink():
            raise ValueError("generated catalog must not be a symlink")
        expected = catalog(skills).encode()
        if write:
            target.write_bytes(expected)
        elif not target.is_file() or target.read_bytes().replace(b"\r\n", b"\n") != expected:
            return [f"{target.relative_to(root)}: missing or stale; run python scripts/sync-shared.py --write"]
    except (OSError, ValueError, RuntimeError) as exc:
        return [f"{target.relative_to(root)}: {exc}"]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh checked-in copies")
    args = parser.parse_args()
    errors = sync(ROOT, write=args.write)
    for error in errors:
        print(f"FAIL: {error}")
    if not errors:
        print("PASS: generated guidance " + ("synchronized" if args.write else "matches sources"))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
