#!/usr/bin/env python3
"""Sync the STM32MP157 manifest into the Compose source directory."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "opengrok" / "src"


def main():
    parser = argparse.ArgumentParser(description="同步 STM32MP157 源码到 OpenGrok")
    parser.add_argument("projects", nargs="*", help="清单中的项目路径，默认同步所有项目")
    args = parser.parse_args()

    # An initialized checkout includes a launcher, also usable by cron.
    repo = shutil.which("repo") or shutil.which(str(SOURCE / ".repo" / "repo" / "repo"))
    if not repo:
        sys.exit("未找到 repo，请按 README.md 安装 Android Repo 并加入 PATH。")
    SOURCE.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    try:
        if not (SOURCE / ".repo" / "manifest.xml").is_file():
            subprocess.run(
                [repo, "init", "-u", "https://gitee.com/zhyantao/manifest.git",
                 "-b", "cross-referencer", "-m", "STM32MP157_V11.xml"],
                cwd=SOURCE, check=True,
            )
        # repo sync refreshes the manifest itself. Never force-replace local checkouts.
        subprocess.run(
            [repo, "sync", "-c", "-j4", "--", *args.projects], cwd=SOURCE, check=True
        )
    except subprocess.CalledProcessError as exc:
        print(f"repo {exc.cmd[1]} 失败，请检查上方错误和仓库读取权限。", file=sys.stderr)
        return exc.returncode
    print(f"同步完成：{SOURCE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
