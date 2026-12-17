#!/usr/bin/env python3
"""Sync projects from the local manifest into the Compose source directory."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "opengrok" / "src"
MANIFEST = ROOT / "manifest" / "example.xml"


def main():
    parser = argparse.ArgumentParser(description="Sync source code to OpenGrok using the local manifest.")
    parser.add_argument("projects", nargs="*", help="Project paths from the manifest (default: all projects).")
    args = parser.parse_args()

    # An initialized checkout includes a launcher, also usable by cron.
    repo = shutil.which("repo") or shutil.which(str(SOURCE / ".repo" / "repo" / "repo"))
    if not repo:
        sys.exit("Android Repo not found. Follow README.md to install repo and add it to PATH.")
    if not MANIFEST.is_file():
        sys.exit(f"Local manifest not found: {MANIFEST}")
    SOURCE.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    print(f"Using local manifest: {MANIFEST}", flush=True)
    try:
        if not (SOURCE / ".repo" / "manifest.xml").is_file():
            subprocess.run(
                [repo, "init", "--standalone-manifest", "-u", MANIFEST.as_uri()],
                cwd=SOURCE, check=True,
            )
        # Standalone init copies the XML. Override that snapshot (or a legacy
        # checkout) on every sync without fetching the old manifest repository.
        subprocess.run(
            [repo, "sync", "--no-manifest-update", "-m", str(MANIFEST),
             "-c", "-j4", "--", *args.projects],
            cwd=SOURCE, check=True,
        )
    except subprocess.CalledProcessError as exc:
        print(f"repo {exc.cmd[1]} failed. Check the error above and your repository access permissions.", file=sys.stderr)
        return exc.returncode
    print(f"Sync complete: {SOURCE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
