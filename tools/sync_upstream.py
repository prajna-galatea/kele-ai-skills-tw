#!/usr/bin/env python3
"""追蹤上游三個倉庫並同步 (with translation pipeline for Simplified Chinese skills)."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "skills" / "kele" / "scripts" / "upstream.json"
STATE_DIR = Path.home() / ".local" / "state" / "kele-ai-tw-sync"

PAIRS = [
    ("指令碼", "腳本"), ("註釋", "註解"), ("體檢", "健檢"), ("旁路", "例外入口"),
    ("落盤", "寫入檔案"), ("護欄", "防護欄"), ("鉤子", "hook"), ("配置文件", "設定檔"),
    ("配置", "設定"), ("其它", "其他"), ("當前宿主", "目前使用的 AI 工具"), ("宿主機", "主機"),
    ("宿主", "AI 工具"), ("用戶", "使用者"), ("計劃", "計畫"), ("實現", "實作"),
    ("對映", "對應"), ("構建", "建置"), ("會話", "對話"), ("本地", "本機"),
    ("標註", "標示"), ("報錯文案", "錯誤訊息文案"),
    ("併行", "並行"), ("高危", "高風險"), ("獲批", "核准"),
    ("各AI 工具", "各 AI 工具"), ("使用AI 工具", "使用 AI 工具"),
    ("複制", "複製"), ("跟蹤", "追蹤"), ("里面", "裡面"), ("這里", "這裡"),
    ("原來", "原來的"), ("語法器", "語法解析器"), ("登入態", "登入狀態"), ("結構體", "結構"),
    ("字節", "位元組"), ("線程", "執行緒"), ("項目", "專案"), ("軟件", "軟體"),
    ("硬件", "硬體"), ("接口", "介面"), ("調用", "呼叫"), ("字段", "欄位"),
    ("變量", "變數"), ("字符串", "字串"), ("數組", "陣列"), ("對象", "物件"),
    ("函數", "函式"), ("導入", "匯入"), ("緩存", "快取"), ("視頻", "影片"),
    ("音頻", "音訊"), ("分辨率", "解析度"), ("刷新", "重新整理"), ("標簽", "標籤"),
    ("聯系", "聯絡"), ("郵箱", "電子郵件"), ("服務器", "伺服器"), ("網絡", "網路"),
    ("數據", "資料"), ("日志", "日誌"), ("調試", "除錯"), ("依賴", "相依"),
    ("原來的的", "原來的"), ("合作物件", "合作對象"),
    ("或使用使用者自己會用的命令", "或用使用者自己會用的命令"),
    ("繞過介面去查介面或資料庫", "繞過介面去查 API 或資料庫"),
    ("不按差異類別預設預設項", "不依差異類別預先指定預設項"),
]

HERE = "skills/kele/SKILL.md"
KELE_OLD = """上游路徑是空的：告訴使用者可以執行下面的命令，然後立刻用本機文件繼續。不等安裝完成。

```bash
python3 skills/kele/scripts/sync_upstream.py install || python skills/kele/scripts/sync_upstream.py install
```
"""
KELE_NEW = """上游技能（grill-with-docs、improve-codebase-architecture 與 pstack 的六支）已隨本倉庫一起安裝，不需要另外下載。`upstream` 裡若有缺的路徑，先告訴使用者哪幾支沒裝到，然後立刻用本機文件繼續，不要自己下載。
"""

KELE_DESC_OLD = "點名設定或升級 Hooks 防護欄同樣只獨立執行 hooks-init.md。其他時候先健檢，再按確認過的短清單推進。平時不自動出現。"
KELE_DESC_NEW = "點名設定或升級 Hooks 防護欄同樣只獨立執行 hooks-init.md。點名導入或注入演化搜尋（autoresearch）工作流同樣只獨立執行 autoresearch.md，當前對話即 Lead、不限代理人。其他時候先健檢，再按確認過的短清單推進。平時不自動出現。"

KELE_BYPASS_OLD = "使用者明確要求設定、初始化或升級 Hooks 防護欄（例如 `/kele 設定 hooks`、`/kele 升級 hooks 防護欄`）：與上面的 `references/plan.md`、`references/spec-audit.md` 同一優先順序。一旦命中，只獨立執行 `references/hooks-init.md`，不健檢，不出步驟清單，嚴禁拉起需求、架構、安全、測試、運維、索引這 6 步全流程，做完紅藍演練就停。"
KELE_BYPASS_NEW = KELE_BYPASS_OLD + "\n\n使用者明確要求導入、注入或啟動演化搜尋（autoresearch）工作流（例如 `/kele 導入演化搜尋`、`/kele 注入 autoresearch`）：與上面的 `references/plan.md`、`references/spec-audit.md`、`references/hooks-init.md` 同一優先順序。一旦命中，只獨立執行 `references/autoresearch.md`，不健檢，不出步驟清單，嚴禁拉起需求、架構、安全、測試、運維、索引這 6 步全流程。在哪一個 AI 工具裡導入就在哪裡當 Lead，不綁定特定廠商。"

KELE_DISCOVER_OLD = "`pstack.map` 給出 poteto-mode、architect、interrogate、create-verification-skill、maintain-verification-skill、tdd 的路徑。"
KELE_DISCOVER_NEW = KELE_DISCOVER_OLD + "`autoresearch` 顯示專案是否已有演化搜尋契約（`docs/autoresearch.md` 或 `program.md`）以及本機是否可用 `alma` CLI。"

KELE_STEP_SKIP_OLD = "命中 `references/hooks-init.md` 獨立例外入口時，同樣不啟動這 6 步。"
KELE_STEP_SKIP_NEW = "命中 `references/hooks-init.md` 或 `references/autoresearch.md` 獨立例外入口時，同樣不啟動這 6 步。\n\n可選打法（預設不強迫一般專案）：演化搜尋（autoresearch）。當健檢發現已有 `docs/autoresearch.md`，或使用者有策略、演算法、評測、效能最佳化等迭代搜索需求時，出步驟清單可加列「演化搜尋（選配）」讓使用者確認是否一併注入；一般 CRUD 專案或使用者未提及時不自動加入。"

KELE_NOLIST_OLD = "只生成沙盒提示詞，或單獨設定/升級 Hooks 防護欄的，也不再出這張清單。"
KELE_NOLIST_NEW = "只生成沙盒提示詞、單獨設定/升級 Hooks 防護欄，或單獨導入演化搜尋（autoresearch）的，也不再出這張清單。"

KELE_STEP6_OLD = "6. 索引：讀 `references/progressive.md`。`AGENTS.md` 和 `CLAUDE.md` 只留程式碼看不出來的隱性資訊和倉庫裡真實存在的檔案路徑，刪掉技術棧介紹、目錄結構說明和情緒化警告。沒有這個檔案就不寫這一行。不寫產品介紹。"
KELE_STEP6_NEW = KELE_STEP6_OLD + "\n- 演化搜尋（選配，僅使用者點名或於步驟清單確認加掛時讀）：讀 `references/autoresearch.md`。當前對話即 Lead，依環境自動適配 Alma 多模型看板或原生 `git worktree`，不綁定單一 AI 工具。"

KELE_FILES_OLD = "kele 只新建或維護 `docs/specs/`、`docs/out-of-scope/`、`docs/adr/`、`docs/deployment-guide.md`，以及根目錄的 `AGENTS.md` 和 `CLAUDE.md`；"
KELE_FILES_NEW = "kele 只新建或維護 `docs/specs/`、`docs/out-of-scope/`、`docs/adr/`、`docs/deployment-guide.md`、`docs/autoresearch.md`（僅於確認注入演化搜尋時；啟用 Alma Autopilot 時可按需附帶 `program.md`），以及根目錄的 `AGENTS.md` 和 `CLAUDE.md`；"

KELE_COMMIT_OLD = "做完就停。不改清單以外的程式碼。例外入口直接改的，改完也停。"
KELE_COMMIT_NEW = KELE_COMMIT_OLD + "\n\n合規自動提交 Git：只要本輪在已有 Git 倉庫的專案內產生了任何有效改動（含程式碼、文件或設定），且全數合規——驗證與測試通過、無未過門禁、未夾帶 `.env`、金鑰、憑據、盲測資料或無關檔案——收尾前直接只暫存本輪改動檔案並執行 `git commit`，不必再詢問使用者；不自動執行 `git init`，也不在未經確認時直接 `git push` 或強推遠端。任一合規條件未達標時禁止提交，停下說明原因。"

PROG_OLD = "- `docs/deployment-guide.md`"
PROG_NEW = "- `docs/deployment-guide.md`\n- `docs/autoresearch.md`（僅在專案已注入演化搜尋工作流時）"

MESSAGE_OLD = 'MESSAGE = "禁止用註解解釋臨時補丁或提醒下一個 Agent，請通過命名、型別或測試表達意圖並直接修復根因。"'
MESSAGE_NEW = 'MESSAGE = "禁止用註解解釋臨時補丁或提醒下一個 Agent；請用命名、型別或測試表達意圖，直接修好根因。"'

FILE_PATCHES = {
    HERE: [
        (KELE_OLD, KELE_NEW),
        (KELE_DESC_OLD, KELE_DESC_NEW),
        (KELE_BYPASS_OLD, KELE_BYPASS_NEW),
        (KELE_DISCOVER_OLD, KELE_DISCOVER_NEW),
        (KELE_STEP_SKIP_OLD, KELE_STEP_SKIP_NEW),
        (KELE_NOLIST_OLD, KELE_NOLIST_NEW),
        (KELE_STEP6_OLD, KELE_STEP6_NEW),
        (KELE_FILES_OLD, KELE_FILES_NEW),
        (KELE_COMMIT_OLD, KELE_COMMIT_NEW),
    ],
    "skills/kele/references/progressive.md": [(PROG_OLD, PROG_NEW)],
    "skills/dune-init/scripts/check_comments.py": [(MESSAGE_OLD, MESSAGE_NEW)],
}

PRESERVE_FILES = [
    "skills/kele/references/autoresearch.md",
    "skills/kele/scripts/sync_upstream.py",
    "skills/kele/scripts/upstream.json",
]

DROP_FILES = ["skills/kele/scripts/sync_upstream.py"]

FORBIDDEN = [
    "配置", "註釋", "體檢", "落盤", "旁路", "鉤子", "指令碼", "用戶", "計劃", "實現",
    "構建", "會話", "宿主", "其它", "sync_upstream.py install", "原來的的",
]


def sh(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=check)


def convert(text: str) -> str:
    out = subprocess.run(
        ["opencc", "-c", "s2twp.json"], input=text, text=True, capture_output=True, check=True
    ).stdout
    for a, b in PAIRS:
        out = out.replace(a, b)
    out = re.sub(r"([\u4e00-\u9fff])hook", r"\1 hook", out)
    out = re.sub(r"hook([\u4e00-\u9fff])", r"hook \1", out)
    out = re.sub(r"沒用到的(AI)", r"沒用到的 \1", out)
    return out


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def current_head(url: str) -> str:
    res = sh(["git", "ls-remote", url, "HEAD"])
    return res.stdout.split()[0] if res.stdout.split() else ""


def clone_upstream(repo: dict, dest: Path) -> None:
    url = repo["url"]
    sparse = repo.get("sparse")
    if sparse:
        sh(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", url, str(dest)])
        sh(["git", "-C", str(dest), "sparse-checkout", "set", *sparse])
    else:
        sh(["git", "clone", "-q", "--depth", "1", url, str(dest)])


def sync_tree(src: Path, dst: Path, convert_it: bool) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    for f in sorted(src.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(src)
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if convert_it and f.suffix in (".md", ".py", ".mjs", ".json", ".txt", ".sh", ".yaml", ".yml"):
            text = convert(f.read_text(encoding="utf-8"))
            out.write_text(text, encoding="utf-8")
        else:
            shutil.copy2(f, out)


def apply_file_patches() -> None:
    for rel, patches in FILE_PATCHES.items():
        path = ROOT / rel
        if not path.exists():
            raise RuntimeError(f"缺檔案：{rel}")
        text = path.read_text(encoding="utf-8")
        for old, new in patches:
            if new in text:
                continue
            if old not in text:
                raise RuntimeError(f"{rel} 找不到要換掉的原文，這次先不自動更新")
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")


def check_forbidden() -> list[str]:
    hits: list[str] = []
    for rel in ("skills/kele", "skills/dune-init"):
        for f in sorted((ROOT / rel).rglob("*")):
            if not f.is_file() or f.suffix not in (".md", ".py"):
                continue
            text = f.read_text(encoding="utf-8")
            for word in FORBIDDEN:
                if word in text:
                    hits.append(f"{f.relative_to(ROOT)}: {word}")
    return hits


def run_tests() -> tuple[bool, str]:
    node = sh(["node", "--test", "test/installer.test.mjs"], cwd=ROOT, check=False)
    py = sh(["python3", "-m", "unittest", "discover", "-s", "test", "-p", "*_test.py"], cwd=ROOT, check=False)
    ok = node.returncode == 0 and py.returncode == 0
    out = (node.stdout + node.stderr + py.stdout + py.stderr)[-4000:]
    return ok, out


def stash_preserved() -> dict[str, bytes]:
    saved: dict[str, bytes] = {}
    for rel in PRESERVE_FILES:
        path = ROOT / rel
        if path.is_file():
            saved[rel] = path.read_bytes()
    return saved


def restore_preserved(saved: dict[str, bytes]) -> None:
    for rel, raw in saved.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)


def main() -> int:
    parser = argparse.ArgumentParser(description="把上游三個倉庫的更新同步進來（含正體中文轉換）。")
    parser.add_argument("--check", action="store_true", help="只檢查上游有沒有更新，不必動檔案")
    parser.add_argument("--dry-run", action="store_true", help="真的跑一次同步與測試，但不 commit、不 push")
    args = parser.parse_args()

    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    preserved = stash_preserved()
    statuses: list[str] = []
    changed = False
    blocked: list[str] = []

    for repo in cfg["repos"]:
        head = current_head(repo["url"])
        if not head:
            statuses.append(f"[查不到] {repo['name']}")
            blocked.append(repo["name"])
            continue
        if head == repo["seen"]:
            statuses.append(f"[最新] {repo['name']} {head[:7]}")
            continue
        statuses.append(f"[有更新] {repo['name']} {repo['seen'][:7]} → {head[:7]}")
        if args.check:
            continue

        with tempfile.TemporaryDirectory() as tmp:
            up = Path(tmp) / "repo"
            clone_upstream(repo, up)
            for src_rel, dst_rel in repo.get("map", {}).items():
                src = up / src_rel
                if not src.exists():
                    raise RuntimeError(f"上游路徑不見了：{repo['name']} {src_rel}")
                sync_tree(src, ROOT / dst_rel, repo["mode"] == "translate")
                changed = True
            for src_rel, ref in repo.get("manual", {}).items():
                src = up / src_rel
                if not src.exists() or sha256(src) != ref["sha256"]:
                    blocked.append(f"{repo['name']} {src_rel}（{ref['ours']} 要人工重譯）")

        if any(b.startswith(repo["name"]) for b in blocked):
            statuses.append(f"  → 有要人工重譯的檔案，這次先不動 {repo['name']}")
            continue
        repo["seen"] = head

    if args.check:
        print("\n".join(statuses))
        return 0

    if blocked:
        print("\n".join(statuses))
        print("需要人工處理：" + "、".join(blocked))
        return 3

    if not changed:
        print("\n".join(statuses))
        return 0

    for rel in DROP_FILES:
        p = ROOT / rel
        if p.exists():
            p.unlink()
    restore_preserved(preserved)
    apply_file_patches()

    hits = check_forbidden()
    if hits:
        sh(["git", "checkout", "--", "."], cwd=ROOT)
        print("翻譯檢查沒過，已還原：" + "；".join(hits[:10]))
        return 3
    ok, out = run_tests()
    if not ok:
        sh(["git", "checkout", "--", "."], cwd=ROOT)
        print("測試沒過，已還原：\n" + out)
        return 3

    if args.dry_run:
        sh(["git", "checkout", "--", "."], cwd=ROOT)
        print("\n".join(statuses))
        print("dry-run：轉換與測試都過，沒有 commit。")
        return 0

    CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sh(["git", "add", "-A"], cwd=ROOT)
    msg = "同步上游：" + "；".join(s for s in statuses if s.startswith("[有更新]"))
    sh(["git", "commit", "-q", "-m", msg], cwd=ROOT)
    sh(["git", "push", "-q", "origin", "HEAD:main"], cwd=ROOT)
    print("\n".join(statuses))
    print("已推送：" + msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
