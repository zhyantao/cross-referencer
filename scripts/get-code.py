#!/usr/bin/env python3
"""Publish the local manifest and sync projects into the Compose source directory."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SOURCE = Path.home() / "opengrok" / "src"
MANIFEST = Path(__file__).resolve().parents[1] / "manifest" / "example.xml"
# Local bare git repository that repo init clones the manifest from.  It lives
# outside SOURCE so the indexer and the container mount never see it.
MANIFEST_GIT = Path.home() / "opengrok" / "manifests.git"


def run_quiet(cmd, *, cwd=None):
    """Run a plumbing command quietly, raising with its stderr on failure."""
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode, cmd, result.stdout, result.stderr
        )
    return result


def publish_manifest():
    """Commit the local manifest into the bare repo used by repo init.

    The commit is skipped when the bare repo already holds the same content.
    """
    if not (MANIFEST_GIT / "HEAD").is_file():
        run_quiet(["git", "init", "--bare", "-q", str(MANIFEST_GIT)])
        run_quiet(
            [
                "git",
                "-C",
                str(MANIFEST_GIT),
                "symbolic-ref",
                "HEAD",
                "refs/heads/master",
            ]
        )
    with tempfile.TemporaryDirectory(prefix="manifest-") as tmp:
        run_quiet(["git", "clone", "-q", str(MANIFEST_GIT), tmp])
        run_quiet(["git", "symbolic-ref", "HEAD", "refs/heads/master"], cwd=tmp)
        shutil.copy2(MANIFEST, Path(tmp) / MANIFEST.name)
        run_quiet(["git", "add", "-A"], cwd=tmp)
        result = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=tmp)
        if result.returncode not in (0, 1):
            raise subprocess.CalledProcessError(
                result.returncode, ["git", "diff", "--cached", "--quiet"]
            )
        if result.returncode == 0:
            return
        run_quiet(
            [
                "git",
                "-c",
                "user.name=cross-referencer",
                "-c",
                "user.email=cross-referencer@localhost",
                "commit",
                "-qm",
                "Update manifest",
            ],
            cwd=tmp,
        )
        run_quiet(["git", "push", "-q", "origin", "master:master"], cwd=tmp)


def needs_init():
    """True when the workspace is uninitialized or uses the legacy standalone layout."""
    if not (SOURCE / ".repo" / "manifest.xml").exists():
        return True
    result = subprocess.run(
        [
            "git",
            "config",
            "--file",
            str(SOURCE / ".repo" / "manifests.git" / "config"),
            "--get",
            "manifest.standalone",
        ],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(
        description="Publish the local manifest and sync source code to OpenGrok."
    )
    parser.add_argument(
        "projects", nargs="*", help="Project names from the manifest (default: all projects)."
    )
    args = parser.parse_args()

    if not os.environ.get("HOME") or not SOURCE.is_absolute():
        sys.exit("Set HOME to an absolute path before syncing.")
    repo = shutil.which("repo") or shutil.which(str(SOURCE / ".repo" / "repo" / "repo"))
    if not repo:
        sys.exit("Android Repo not found. Follow README.md to install repo and add it to PATH.")
    if not MANIFEST.is_file():
        sys.exit(f"Local manifest not found: {MANIFEST}")
    SOURCE.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    print(f"Publishing {MANIFEST} to {MANIFEST_GIT.as_uri()}", flush=True)
    try:
        publish_manifest()
        if needs_init():
            subprocess.run(
                [repo, "init", "-u", MANIFEST_GIT.as_uri(), "-m", MANIFEST.name],
                cwd=SOURCE,
                check=True,
            )
        subprocess.run(
            [repo, "sync", "-c", "-j4", "--", *args.projects],
            cwd=SOURCE,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        cmd = exc.cmd[:2] if isinstance(exc.cmd, list) else exc.cmd
        print(
            f"Command {' '.join(map(str, cmd))} failed with exit code {exc.returncode}. "
            "Check the error above and your repository access permissions.",
            file=sys.stderr,
        )
        if exc.stderr:
            print(exc.stderr, file=sys.stderr)
        return exc.returncode
    print(f"Sync complete: {SOURCE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
