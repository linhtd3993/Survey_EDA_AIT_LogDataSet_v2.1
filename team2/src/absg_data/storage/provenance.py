"""Run evidence: runtime and Git state and an archive of the package code, for reproducible runs."""

import shutil
import subprocess
import sys
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from absg_data.storage.files import resource_reference, sha256


def package_root() -> Path:
    """Locate installed package code independently of the calling subpackage."""
    return Path(__file__).resolve().parents[1]


RUN_DOCUMENT_VERSION = "1.0.0"


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def runtime_fingerprint(project: Path) -> dict:
    """Execution versions are part of checkpoint compatibility, not merely log metadata."""
    lock = project / "uv.lock"
    return {
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "packages": {
            name: version(name) for name in ("duckdb", "numpy", "PyYAML", "jsonschema", "pytz")
        },
        "lock_sha256": sha256(lock) if lock.is_file() else None,
    }


def archive_code(root: Path, run_folder: Path) -> list[dict]:
    """Copy every module of this package into the run, so any job can be re-executed."""
    destination = run_folder / "code"
    destination.mkdir(parents=True, exist_ok=False)
    references = []
    package = package_root()
    for module in sorted(package.rglob("*.py")):
        archived = destination / module.relative_to(package)
        archived.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(module, archived)
        references.append(resource_reference(root, archived))
    return references


def _git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *arguments], capture_output=True, text=True, check=False
    )


def document_commit_status(root: Path, relative_path: str) -> dict:
    """Measure whether a document is tracked and identical to HEAD (workflow locks by commit)."""
    path = root / relative_path
    tracked = _git(root, "ls-files", "--error-unmatch", "--", relative_path).returncode == 0
    unchanged = (
        tracked and _git(root, "diff", "--quiet", "HEAD", "--", relative_path).returncode == 0
    )
    head = _git(root, "rev-parse", "HEAD")
    return {
        "path": relative_path,
        "sha256": sha256(path),
        "git_commit": head.stdout.strip() if head.returncode == 0 else None,
        "committed": unchanged,
    }
