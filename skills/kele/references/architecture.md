# 架構

對人類友好，是人讀著順。對 AI 友好，是訓練語料最密、強型別、編譯器報錯確定、沒有隱式魔法。

衝突時選對 AI 友好。禁止為了優雅再抽一層。禁止引入小眾框架。

## 新專案

使用者沒指定技術棧，就按下面落地，不多加一套：

- Web 前端：React + TypeScript + Tailwind CSS。
- 後端只留一個：預設 Go；使用者要 Python 就用 FastAPI；使用者要 JavaScript 就用 TypeScript（Node）。
- 資料：對外服務需要留存時用 PostgreSQL。需要快取或佇列時再加 Redis。
- 部署：只有含對外網路服務的專案才寫一份 Docker Compose。純本機腳本和 CLI 不配部署。

使用者明確指定了別的棧，用使用者的棧。不勸回預設棧。

iOS、Android 和桌面殼沿用該平臺的官方工程，不改成 Web 前端。

## 老專案

尊重已經在跑的棧。不重寫，不換框架，不搬目錄，不升級大版本。

只補兩件事：目錄職責從現有目錄名能看懂；對外介面補到型別或結構能讓編譯器報錯。一對目錄本來就會互相引用，就不加邊界。不把業務程式碼搬進新目錄來換通過。

已有對外服務的，不把它改成另一套部署。本來沒有對外程序的，不加 Compose。

## 清理 AI 規則檔案

對專案進行架構或梳理時，必須瘦身倉庫裡已有的各 AI 工具規則 md 檔案（專案鐵律檔案），包括 `AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、`.cursorrules`、`.cursor/rules/*`、`.claude/rules/*`、`.windsurfrules`、`.windsurf/rules/*`、`.github/copilot-instructions.md`、`.github/instructions/*`、`.clinerules`、`.agent/rules/*` 等（參考探測結果 `ai_rules`）。只處理已存在的檔案，不為沒用到的工具新建規則檔案，不動 `README.md` 和業務文件。

- 立刻刪掉：模型自己掃一眼原始碼、相依清單或目錄就能看懂的技術棧介紹、目錄結構說明，以及所有情緒化的「求你別亂改」類警告（如恐嚇、祈求式口號與無事實依據的泛泛禁令）。
- 必須留下：模型從當前倉庫程式碼本身絕對看不出來的隱性資訊，例如沒在程式碼裡直接引用但外部仍在相依的遺留外部介面、外部 API / SDK 說明與非顯式契約、程式碼之外的環境或業務暗坑，以及指向倉庫真實檔案的索引路徑。

核對程式碼後再刪；拿不準是否屬於程式碼看不出來的隱性約束時，先保留或向使用者確認，不盲刪。只刪冗餘段落，不直接刪掉原有規則檔案本身，也不把刪掉的技術棧或目錄樹搬去其他 md 檔案。

## 定型之後

棧和目錄邊界寫進 `docs/adr/` 之後，按空專案與老專案分別處理：

- **空專案初始化**：先按本技能同級的 `../dune-init/SKILL.md` 做無註解、1 個官方 Lint、目錄邊界守衛（動過的檔案能被原語法解析器再解析且原建置通過，做不到就撤回）。目前使用的 AI 工具是 Antigravity 時，註解 hook 寫入工作區 `.agents/hooks.json`，不寫入 `.cursor/hooks.json`，也不沿用工作區裡只掛 Cursor 的舊 dune-init。完成後自動讀 `references/hooks-init.md`，確認畫皮/骨架目錄與真實命令後合併追加目前使用的 AI 工具兩層防護欄並完成紅藍演練。
- **老專案架構或梳理**：嚴禁在詢問使用者前自動呼叫 `dune-init`、執行 `git init` 或寫入任何 hook 檔案。若探測結果 `hooks` 為空，先用互動選項卡片詢問使用者是否一併補配 Hooks 防護欄（第一項標示推薦預設）；使用者選跳過或不補配則立刻結束，專案目錄內不得新增任何 hook 設定或腳本；使用者明確確認後再讀 `references/hooks-init.md`（僅在使用者明確點名 `dune-init` 時才執行 `../dune-init/SKILL.md`）。
- **Antigravity hook**：目前使用的 AI 工具是 Antigravity 時，架構步必須檢查 `antigravity_hook`。`ready` 才算配好。`missing`、`stale`、`partial` 都先用選項卡片詢問是否只補這一家，第一項推薦補上。確認後讀同級 `../dune-init/SKILL.md` 的「寫完必須檢查」，把註解 hook 合併進 `.agents/hooks.json`，命令指向技能目錄裡的 `check_comments.py --hook antigravity`，不要指向 `dune_comments.py` 或 `--hook cursor`。然後讀 `references/hooks-init.md`，只合並這一家的兩層防護欄。不刪存量註解，不改其他AI 工具的 hook，不執行 `git init`。使用者選跳過則不寫 hook 檔案。

## 完成

- 選用的棧寫在一份 ADR 裡，並寫明沒有同時上第二套後端。
- 新的 Web 專案能指出入口，以及兩個名字能說明職責、互不引用的目錄。
- 純本機腳本和 CLI 的 diff 裡沒有 Docker Compose，也沒有部署手冊。
- 老專案的 diff 裡沒有整目錄搬遷，沒有第二份 Lint 設定，沒有相依大版本升級。
- 倉庫裡已有的各 AI 工具規則檔案已完成瘦身：技術棧介紹、目錄結構說明和情緒化警告已刪掉，程式碼看不出來的隱性資訊完整保留，未誤刪非規則文件。
- 空專案或經使用者確認補配防護欄的老專案，已按 `references/hooks-init.md` 完成目前使用的 AI 工具兩層 hook 合併與紅藍演練；選跳過或未要求補配的老專案未執行 `git init`，未呼叫 `dune-init`，也未寫入任何 hook 設定或腳本。目前使用的 AI 工具是 Antigravity 時，`antigravity_hook` 已是 `ready`，或使用者選跳過且 hook 檔案保持原樣。

建置或型別檢查失敗：撤回這一批，不手工改邏輯繞過報錯。
