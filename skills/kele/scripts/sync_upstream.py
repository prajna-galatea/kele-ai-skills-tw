#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "upstream.json"
MAGPIE = Path("/Applications/magpie.app/Contents/MacOS/magpie")


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True)


def main() -> int:
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("找不到 upstream.json")
        return 2
    own = cfg.get("self", {})
    url = own.get("url", "")
    cache = Path(own.get("cache", "~/.cache/kele-ai-tw/repo")).expanduser()
    cache.parent.mkdir(parents=True, exist_ok=True)
    if (cache / ".git").is_dir():
        run(["git", "-C", str(cache), "fetch", "-q", "--depth", "1", "origin", "main"])
        run(["git", "-C", str(cache), "reset", "-q", "--hard", "FETCH_HEAD"])
    else:
        if cache.exists():
            shutil.rmtree(cache)
        cloned = run(["git", "clone", "-q", "--depth", "1", url, str(cache)])
        if cloned.returncode != 0:
            return 1
    synced = run([sys.executable, str(cache / "tools" / "sync_upstream.py")], cwd=cache)
    if synced.returncode != 0:
        print("同步沒有完成，請看上面輸出")
        return synced.returncode
    if MAGPIE.exists():
        run([str(MAGPIE), "library", "skill", "update"])
        print("magpie 技能庫已更新")
    else:
        print("這台沒有 magpie，技能庫沒有更新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
