# Hooks 防護欄初始化

觸發時機（其餘情況絕不載入）：
- 明確點名設定/升級 Hooks 防護欄：獨立例外入口，只執行本份，不健檢，不拉起 6 步全流程，做完就停。
- 空專案初始化：在「架構」步定型與 `dune-init` 之後自動銜接本份。
- 老專案做架構或梳理：僅當探測到專案缺少 Hooks 防護欄時，用選項卡片詢問使用者是否一併補配，確認後再執行。
- 目前使用的 AI 工具是 Antigravity 且 `antigravity_hook` 不是 `ready`：架構步確認後執行本份，只補 `.agents/hooks.json` 這一家。其他AI 工具已有 hook 不算已配好。

## 1. 先讀真實倉庫再確認

禁止編造路徑與命令。生成設定前，必須先掃描真實倉庫目錄、建置清單（`package.json`、`pyproject.toml`、`go.mod`、`Cargo.toml`、`Makefile`）與已有 hook 檔案（參考 `hooks` 探測結果），整理四項事實：

- **畫皮目錄**：純前端樣式、展示元件、靜態文案等低風險可一鍵撤回目錄。
- **骨架目錄**：後端介面、資料庫 Schema 與遷移、鑑權許可權、核心業務邏輯與部署設定。
- **真實命令**：倉庫內實際可執行的快速檢查（Lint/型別檢查）與骨架模組測試命令；不存在則標「無」，嚴禁編造。
- **目前使用的 AI 工具與執行時**：確認當前實際使用的 Agent（只配這一家，不為沒用到的 AI 工具建檔案）以及本機可用的 JSON 解析執行時（優先 `node`，其次 `python3`/`python`，嚴禁強相依 `jq`）。目前使用的 AI 工具是 Antigravity 時，去註解按同級 `../dune-init/SKILL.md` 寫入 `.agents/hooks.json`，不要寫入 `.cursor/hooks.json`，也不要沿用專案裡只認識 Cursor 的舊腳本。

確認目錄劃分、真實命令與啟用層級時，必須優先呼叫目前使用的 AI 工具的互動式提問工具：Cursor 的 `AskQuestion`、Claude Code 的 `AskUserQuestion`、Gemini CLI 的 `ask_user`、Antigravity 的互動提問面板。彈出可點選的選項卡片，第一項標示推薦預設。嚴禁只輸出大段純文本讓使用者打字回覆。僅在無這些工具的純命令列或無介面環境，才降級為純文本提問。核准後再寫入檔案。

## 2. 追加設定與兩層最小腳本

腳本放入目前使用的 AI 工具目錄（如 `.cursor/hooks/`、`.claude/hooks/`、`.agents/hooks/`）。hook 命令一律顯式帶直譯器（如 `node <腳本>` 或 `python3 <腳本> || python <腳本>`），跨 Windows/macOS 執行，不強相依 `chmod +x`。生成的 hook 腳本本身不寫註解或多餘說明字串，避免觸發 `dune-init` 註解檢查。已有 hook 設定（尤其是 `dune-init` 的註解檢查）必須合併追加，嚴禁覆蓋或刪除既有條目。Antigravity 與註解檢查共用一份 `.agents/hooks.json`，按 hook 名追加。

Hooks 不做事前高風險命令攔截（交給AI 工具原生審批），也不做任何金鑰、私鑰、憑據或 `.env` 檢查（留給安全步處理）。只設定當前實際使用的這一家 AI AI 工具的以下兩層 hook，**不設定或修改 `git pre-commit`，不修改 `core.hooksPath`，不執行 `git init`，嚴禁觸碰當前專案目錄以外的任何父倉庫 `.git`**：

1. **改後路徑分流快檢（按目錄輕重分流）**
   - 從 `stdin` JSON 讀取改動路徑：僅命中畫皮目錄直接放行；命中骨架目錄且存在真實快檢命令時，僅對受影響範圍跑輕量靜態/型別檢查（設定超時，如 15 秒，超時放行不卡死）。

2. **完工門禁（Stop 輕追問）**
   - **本輪防作弊審計**：只查本輪新增改動裡的跳過測試與繞過型別作弊項（新增 `.skip`/`xit`/`it.only`、`@ts-ignore`），不誤殺正常重構刪除舊測試或 CLI 正常日誌；必須排除 hook 腳本自身目錄（`.cursor/hooks/`、`.claude/hooks/`、`.codex/hooks/`、`.github/hooks/`、`.windsurf/hooks/`、`.agents/hooks/`），防止掃描規則字面量造成自咬誤報。
   - **骨架真驗收**：僅當本輪改動觸碰骨架目錄且存在真實快速驗證命令時執行；純畫皮改動直接放行。
   - **防死迴圈紅線**：嚴格遵守AI 工具返回協議；Cursor 的 `loop_count > 0`、Claude Code 或 Codex 的 `stop_hook_active` 為真，或 Antigravity 的 `continuationActive` 為真、`executionNum` > 0 時立刻放行；識別不了事件或腳本異常時放行，絕不卡死對話。

## 3. AI 工具返回協議（嚴禁混用）

- **Cursor**（`.cursor/hooks.json`）：`stop` 追問必須退出碼 `0` 且 stdout 輸出 `{"followup_message":"..."}`（非零退出預設放行）。
- **Claude Code**（`.claude/settings.json`）：`Stop` 追問退出碼 `0` 且 stdout 輸出 `{"decision":"block","reason":"..."}`，禁止輸出 `continue: false`。
- **Antigravity**（`.agents/hooks.json`）：改後快檢掛 `PostToolUse`，`matcher` 為 `write_file|edit_file`，路徑取 `toolCall.args.Path`，處理函式放在 `hooks` 裡，`timeout` 為 15。命中畫皮或超時輸出 `{}`；骨架快檢失敗仍退出碼 `0`，用 `overwriteResult` 把失敗原文交給 Agent。完工門禁掛 `Stop`，追問必須退出碼 `0` 且 stdout 輸出 `{"decision":"continue","reason":"..."}`。`SessionStart`、`PreInvocation`、`Stop` 的命令直接放在事件陣列裡，不要再包一層 `hooks`。Windows 命令只能是一條雙引號的 `python "<腳本絕對路徑>"`，不要 `python3 || python`，不要單引號。不要用 `followup_message`，也不要 `decision` 為 `block` 或 `deny`。非零退出會被忽略並放行。這不是 Gemini CLI。IDE 1.107.0（關於頁 2.0.x）在 Windows 上不會啟動這些命令。CLI 再把同一 hook 合併進 `%USERPROFILE%\.gemini\config\hooks.json`。
- **其他AI 工具**（Codex / Copilot / Gemini CLI / Windsurf）：嚴格對齊 `../dune-init/SKILL.md` 中的事件名與返回協議。

## 4. 強制紅藍演練與完成

寫入檔案後必須在當前對話跑通 2 次最小實測，並在回覆裡給出命令、退出碼與關鍵輸出原文（未驗證不算完成）：

1. **乾淨基線實測**：在不放臨時樣本時直接執行 `Stop` hook，確認直接放行（驗證不會自咬 hook 腳本本身）；若專案啟用了 `dune-init` 註解檢查，同步確認新生成的 hook 腳本通過該檢查（退出碼 `0`）。
2. **完工門禁實測**：用臨時樣本模擬新增 `.skip` 或 `@ts-ignore`（或骨架報錯），確認 `Stop` 返回該AI 工具正確的追問 JSON，且帶熔斷標誌（`loop_count > 0`、`stop_hook_active: true` 或 `continuationActive: true`）時正常放行。Antigravity 另測一次 `PostToolUse`：畫皮路徑輸出 `{}`，骨架快檢失敗輸出 `overwriteResult`。

演練結束後清除全部臨時樣本，確認工作區無殘留，並提示使用者將 hook 設定與腳本提交至 Git 團隊共享。若實測失敗且無法當場修通，撤回本次新增的 hook 設定與腳本並停下說明。
