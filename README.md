# kele-ai-tw

`kuidream/kele-ai-skills` 的**正體中文台灣版**：10 支技能，全部是正體中文（台灣用語），或上游英文原文。

平時不用管。要搭專案或補缺口時，在對話裡輸入 `/kele`。`/kele` 不會自己出現，`dune-init` 也只在被點名時執行。不輸入 `/kele` 不會開始這套流程。

## 裡面有什麼

| 技能 | 誰寫的 | 說明 |
| --- | --- | --- |
| `kele` | 原版，翻成正體中文台灣版 | 主入口。先健檢專案，給一張步驟清單，你確認才動手。 |
| `dune-init` | 原版，翻成正體中文台灣版 | 用官方語法解析器刪註解、接上官方 Lint、裝 hook 檢查。 |
| `grill-with-docs` | 原版上游，**本倉庫改寫** | 追問計畫或設計，順手寫下 `GLOSSARY.md` 與 ADR。**上限兩輪、合計最多 10 題**。改寫說明見下。 |
| `improve-codebase-architecture` | 上游英文原文 | 掃出架構可以「加深」的地方，出 HTML 報告，再追問你要動哪一個。 |
| `poteto-mode` | 上游英文原文 | 嚴謹工作的風格模式（concise、查證、少廢話）。 |
| `architect` | 上游英文原文 | 先畫型別、簽名、模組結構再寫程式。 |
| `interrogate` | 上游英文原文 | 對一個改動做對抗式審查。 |
| `create-verification-skill` | 上游英文原文 | 幫專案產生一支「像使用者一樣操作」的驗證技能。 |
| `maintain-verification-skill` | 上游英文原文 | 定期維護那支驗證技能與功能地圖。 |
| `tdd` | 上游英文原文 | 明確要求 TDD 或要回歸測試時才用的紅綠重構流程。 |

10 支全部關掉了自動觸發（`disable-model-invocation: true`）：不會自己跳出來搶你的對話，只有你點名（`/kele`、`/dune-init`、`/grill-with-docs` 等）才會動。

## 安裝

```bash
npx kele-ai-tw
```

預設會裝上面 10 支，裝到 Cursor、Claude Code 和 Antigravity。目前目錄裡已經有 `kele` 或 `dune-init` 副本時，會一併用本倉庫最新版蓋掉。

只裝 `kele` 和 `dune-init`：

```bash
npx kele-ai-tw --minimal
```

更新：

```bash
npx kele-ai-tw update
```

也可以直接用 `skills` 技能安裝器（本倉庫就是一個技能倉）：

```bash
npx skills add prajna-galatea/kele-ai-skills-tw -g -y -a cursor claude-code antigravity \
  --skill kele --skill dune-init --skill grill-with-docs --skill improve-codebase-architecture \
  --skill poteto-mode --skill architect --skill interrogate --skill create-verification-skill \
  --skill maintain-verification-skill --skill tdd
```

## 使用

在 Cursor、Claude Code 或 Antigravity 裡輸入 `/kele`。後面可以加一句人話，例如 `/kele 只補測試`，也可以不寫。它先健檢，給你一張短清單，你確認後才動手。

`/kele` 後面是改文案、調樣式、小修缺陷、改名：直接改，不出題，也不出步驟清單。

在 Plan 模式裡輸入 `/kele <需求>`，只給出一份機械可執行的改造計畫，核准前不改檔案。

`/kele 梳理老專案需求`、`/kele 核對需求與程式碼衝突`、`/kele 清理舊需求文件`：只核對需求與程式碼的差異並寫進文件，不拉起全量初始化。

`/kele 設定 hooks` 或 `/kele 升級 hooks 防護欄`：只設定或升級目前這個 AI 工具的 hooks，做完紅藍演練就停。

`/kele 導入演化搜尋` 或 `/kele 注入 autoresearch`：把「安全題本 → 獨立 worktree 並行正交突變 → 獨立盲審 → 確定性裁判 Keep-or-Revert → 錯題本回饋 → 收斂停手」的演化搜尋工作流注入專案（寫入 `docs/autoresearch.md` 與根索引）。**在哪一個 AI 工具裡導入就在哪裡當 Lead**，不綁定特定廠商；有 `alma` CLI 時優先接 Alma 異質多模型看板，沒有時自動降級原生子代理或 `git worktree`。一般 `/kele` 健檢出步驟清單時也可選加掛，不強迫一般 CRUD 專案使用。

`/grill-with-docs <主題>`：把一個計畫或設計問到清楚（最多兩輪、十題），順手把說定的詞彙寫進 `GLOSSARY.md`、把難反悔的決策寫成 ADR。細節見 `skills/grill-with-docs/SKILL.md`。

## 與原版的差別

1. **正體中文、台灣用語**：`kele` 和 `dune-init` 全部從簡體轉成正體，並把作者用詞改成台灣講法（見 `改動說明.md` 的對照表）。
2. **`grill-with-docs` 改寫成能自己跑完**：原版正文只有一行「去呼叫 `grilling` 和 `domain-modeling`」，而這兩支上游技能是自動觸發的、預設沒裝，所以原版裝下來是空殼。本倉庫把兩支的正文搬進 `skills/grill-with-docs/references/`（不給它們獨立技能入口，於是仍然只在你點名時才讀），並加上「最多 2 輪、合計 10 題」的上限，避免追問停不下來。
3. **不再從 GitHub 拉上游技能**：8 支上游技能直接放在本倉庫的 `skills/` 裡，安裝一次到齊，不需要 `sync_upstream.py`。
4. **可選注入的演化搜尋（autoresearch）工作流**：新增 `skills/kele/references/autoresearch.md`，支援獨立例外入口（`/kele 導入演化搜尋`／`/kele 注入 autoresearch`）與健檢選配加掛；Lead 可抽換為任何代理人程式，支援 Alma 異質多模型看板與原生 `git worktree` 雙路線適配。


## 上游追蹤

`skills/kele/scripts/upstream.json` 記著三個上游倉庫與上次同步到的 commit。追蹤不靠排程，是在 `/kele` 健檢時順手檢查：`skills/kele/scripts/discover.py` 會用 `git ls-remote` 比對三個上游的 HEAD，結果放在 JSON 的 `upstream_updates`（沒有更新時是空的）。

`upstream_updates` 不是空的時候，`/kele` 會先告訴你哪個上游有新版本，再執行 `skills/kele/scripts/sync_upstream.py`：

- 抓本倉庫到 `~/.cache/kele-ai-tw/repo`，跑 `tools/sync_upstream.py`：同步上游、跑測試、全過才 commit 並推回本倉庫（`~/.cache/kele-ai-tw/repo` 的 `tools/sync_upstream.py` 也可以單獨手動跑，`--check` 只看不比對後續動作）。
- 推完之後呼叫 magpie 的 CLI（`magpie library skill update`），把更新寫進 `~/.config/magpie/library/skills/`；不另外複製到 `~/.cursor/skills` 等目錄（那些由 magpie 管）。
- `kuidream/kele-ai-skills`：`kele`、`dune-init` 的更新會自動轉成正體中文台灣用語（OpenCC `s2twp`＋術語對照表＋本倉庫兩處客製）。
- `cursor/plugins` 的 `pstack`：六支技能原文照搬。
- `mattpocock/skills`：`improve-codebase-architecture` 與 `grilling`、`domain-modeling`、`ADR-FORMAT.md`、`GLOSSARY-FORMAT.md`（放進 `grill-with-docs/references/`）都是英文原文照搬，不翻譯。
- 轉換後若出現漏翻的簡體用語（對照表沒收的字）或測試沒過，會自動還原、不推。

## 授權與出處

本倉庫以 MIT 授權釋出（見 `LICENSE`）。含第三方內容的完整授權與出處見 `第三方授權.md`：

- 原版：<https://github.com/kuidream/kele-ai-skills>（原倉庫無 LICENSE 檔，`package.json` 標 MIT）。
- `grill-with-docs` 的參考內容譯自 Matt Pocock 的 `grilling`、`domain-modeling`（MIT，<https://github.com/mattpocock/skills>）。
- 另外六支上游技能原文取自 `cursor/plugins` 的 `pstack`（MIT，© 2026 Lauren Tan，<https://github.com/cursor/plugins>）。
- 基準版本與改動細節記在 `改動說明.md`。
