---
name: kele
description: 使用者輸入 /kele 時才執行。改文案、調樣式、小修缺陷、改名直接改。Plan 模式或功能開發、重構規劃只讀 plan.md，核准前不改檔案。梳理老專案需求、核對需求與程式碼衝突或清理舊需求文件與 plan.md 同一優先順序，只獨立執行 spec-audit.md，嚴禁進入需求、架構、安全、測試、運維、索引這 6 步。點名設定或升級 Hooks 防護欄同樣只獨立執行 hooks-init.md。點名導入或注入演化搜尋（autoresearch）工作流同樣只獨立執行 autoresearch.md，當前對話即 Lead、不限代理人。其他時候先健檢，再按確認過的短清單推進。平時不自動出現。
disable-model-invocation: true
---

# kele

只在使用者輸入 `/kele` 時執行。平時不出現。只記這一個入口。

對 AI 友好優先於對人類教條友好：強型別、編譯器報錯確定、訓練語料密、沒有隱式魔法。漸進式揭露：細則留在單獨文件裡，做到哪一步再開啟哪一步。

## 例外入口

這是唯一例外入口，放在健檢之前。

`/kele` 後面的意圖已經明確是改文案、調樣式、小修缺陷、改名：不出題，不出步驟清單，直接改。動手時不讀 `references/`。

當前是 Plan 模式，或這句話是在做功能開發、重構的規劃：只讀 `references/plan.md`。動手時不讀其他 reference，不出步驟清單，核准前不改檔案。這句話若是梳理老專案需求、核對需求與程式碼衝突或清理舊需求文件，走下一條。

使用者要梳理老專案需求、核對需求與程式碼衝突或清理舊需求文件：與上面的 `references/plan.md` 同一優先順序。一旦命中，只獨立執行 `references/spec-audit.md`，不健檢，不拉起全量初始化。嚴禁拉起需求、架構、安全、測試、運維、索引這 6 步全流程。

上面三條在改過程式碼或交出計畫之後，收尾只額外開啟 `references/sandbox-prompt.md`。除此之外不讀別的 reference。

使用者要給剛剛的任務、上一輪或當前對話裡已經做過的事，單獨生成給 grokbot 的測試提示詞。例如 `/kele 幫我生成一下剛剛的任務給 grokbot 測試的提示詞`。與上面幾條同一優先順序。一旦命中，只讀 `references/sandbox-prompt.md` 並按它輸出。不健檢，不改檔案，不出步驟清單。上一輪不必是 `/kele` 做的。嚴禁拉起需求、架構、安全、測試、運維、索引這 6 步全流程。

使用者明確要求設定、初始化或升級 Hooks 防護欄（例如 `/kele 設定 hooks`、`/kele 升級 hooks 防護欄`）：與上面的 `references/plan.md`、`references/spec-audit.md` 同一優先順序。一旦命中，只獨立執行 `references/hooks-init.md`，不健檢，不出步驟清單，嚴禁拉起需求、架構、安全、測試、運維、索引這 6 步全流程，做完紅藍演練就停。

使用者明確要求導入、注入或啟動演化搜尋（autoresearch）工作流（例如 `/kele 導入演化搜尋`、`/kele 注入 autoresearch`）：與上面的 `references/plan.md`、`references/spec-audit.md`、`references/hooks-init.md` 同一優先順序。一旦命中，只獨立執行 `references/autoresearch.md`，不健檢，不出步驟清單，嚴禁拉起需求、架構、安全、測試、運維、索引這 6 步全流程。在哪一個 AI 工具裡導入就在哪裡當 Lead，不綁定特定廠商。

上面都不是，才繼續下面的健檢。

## 先探測

在目標專案根目錄執行：

```bash
python3 skills/kele/scripts/discover.py || python skills/kele/scripts/discover.py
```

當前目錄不是本倉庫時，改為執行本技能目錄下的 `scripts/discover.py`，工作目錄仍是目標專案。先 `python3`，退出碼 127 再用 `python`。

讀完 JSON 再往下。此時不要讀 `references/`。`project` 區分空專案和老專案。`modules` 六項的值是「已有」「已有（待核對）」或「缺失」。安全或測試是「已有（待核對）」時不能跳過，要按對應 reference 核對底線。`ai_rules` 列出倉庫裡已有的各 AI 工具規則 md 檔案，架構和梳理時按規則瘦身。`hooks` 列出倉庫裡已有的各 AI 工具 hook 設定，架構初始化時據此決定自動補配、詢問補配或合併追加。目前使用的 AI 工具是 Antigravity 時還要看 `antigravity_hook`：只有 `ready` 才算這一家已配好，倉庫裡另有 `.cursor/hooks.json` 之類不算。`upstream.guard` 的 `cursor` 或 `claude` 有路徑才跑 `/guard`。`upstream` 裡還有 grill-with-docs、improve-codebase-architecture、pstack。`pstack.map` 給出 poteto-mode、architect、interrogate、create-verification-skill、maintain-verification-skill、tdd 的路徑。`autoresearch` 顯示專案是否已有演化搜尋契約（`docs/autoresearch.md` 或 `program.md`）以及本機是否可用 `alma` CLI。

`upstream_updates` 不是空的時候，表示上游三個倉庫有比本倉庫更新的版本（每項有名稱、已同步的 `seen`、上游的 `head`）。先告訴使用者哪幾個上游有更新，再執行本技能目錄下的 `scripts/sync_upstream.py`（先 `python3`，退出碼 127 再用 `python`）：它會把上游更新同步進本倉庫、跑測試，成功後更新 magpie 技能庫。跑完照新的內容繼續；它失敗就說明原因，照原本的內容繼續。

`frameworks` 裡出現 Angular、Astro、Electron、Expo、Flutter、Next.js、Nuxt、React、React Native、Ray、Svelte、Vue，或倉庫裡已有 Web 頁面入口，視為 Web 前端。iOS、Android、桌面殼和 CLI 不是 Web 前端。純後端也不是。

### 決定跑哪些

結合健檢和使用者這句話。使用者沒加話也要判斷。結果是完整 6 步、其中幾步、或單步。

順序固定：

1. 需求。對應「需求文件」。
2. 架構。對應「架構/Lint」。
3. 安全。對應「安全設定」。
4. 測試。對應「測試/驗證」。
5. 運維。對應「部署運維」。
6. 索引。對應「根索引檔案」。

命中 `references/plan.md`、`references/spec-audit.md`，或本輪只生成沙盒提示詞時，這 6 步不啟動。命中 `references/hooks-init.md` 或 `references/autoresearch.md` 獨立例外入口時，同樣不啟動這 6 步。

可選打法（預設不強迫一般專案）：演化搜尋（autoresearch）。當健檢發現已有 `docs/autoresearch.md`，或使用者有策略、演算法、評測、效能最佳化等迭代搜索需求時，出步驟清單可加列「演化搜尋（選配）」讓使用者確認是否一併注入；一般 CRUD 專案或使用者未提及時不自動加入。

沒加話時：空專案跑齊 6 步；老專案只跑「缺失」和「已有（待核對）」的步，「已有」跳過。使用者點了名，就以這句話為準；使用者要求對專案做架構或專案梳理時，包含「架構」步並清理倉庫裡已有的各 AI 工具規則 md 檔案。使用者說某步不要，就去掉，後面的步驟繼續。一步暫時做不了，也跳過並繼續，不把整次停掉。

先給出只要步驟名的清單，等使用者確認。沒確認不動檔案。例外入口已經直接改、只讀計畫、或已進入需求核對的，不再出這張清單。只生成沙盒提示詞、單獨設定/升級 Hooks 防護欄，或單獨導入演化搜尋（autoresearch）的，也不再出這張清單。

## 做到哪步再讀

一次只打開當前這一份。禁止把 `references/` 全部讀進上下文。Web 前端且這一步會改頁面時，再開啟 `references/ui-ux.md`。原生端和 CLI 不開啟它。

1. 需求：讀 `references/specs.md`。追問規則只在那一份。
2. 架構：讀 `references/architecture.md`。若倉庫已有各 AI 工具規則 md 檔案，按其中原則立刻刪掉看程式碼就能懂的技術棧介紹、目錄結構說明和情緒化警告，只留程式碼看不出來的隱性資訊。交給 dune-init 時，讀本技能同級的 `../dune-init/SKILL.md`，不要讀工作區 `.agents/skills/dune-init` 裡更舊的那份。目前使用的 AI 工具是 Antigravity 時，去註解的 hook 只寫工作區 `.agents/hooks.json`，不寫 `.cursor/hooks.json`。空專案在定型與 dune-init 後自動銜接 `references/hooks-init.md`；老專案架構或梳理時不自動跑 `dune-init` 也不自行 `git init`，缺少 Hooks 防護欄時先彈窗詢問，未確認不寫任何 hook 檔案，確認後再讀。目前使用的 AI 工具是 Antigravity 且 `antigravity_hook` 不是 `ready` 時，同一張卡片裡詢問是否只補這一家；確認後按同級 `../dune-init/SKILL.md` 把註解 hook 合併進 `.agents/hooks.json`，不刪存量註解，再讀防護欄。沒有正文就停在這一步並說明。
3. 安全：`upstream.guard` 有路徑就跑 `/guard`，沒有就讀 `references/security.md`。
4. 測試：讀 `references/testing.md`。預設不跑 `interrogate`，也不並行拉起多個模型。只有使用者這次明確要求審查時，才做一次單模型或輕量審查。超時、配額或任何失敗立刻停止審查，用已經拿到的證據收尾。禁止掛起。
5. 運維：讀 `references/ops.md`。
6. 索引：讀 `references/progressive.md`。`AGENTS.md` 和 `CLAUDE.md` 只留程式碼看不出來的隱性資訊和倉庫裡真實存在的檔案路徑，刪掉技術棧介紹、目錄結構說明和情緒化警告。沒有這個檔案就不寫這一行。不寫產品介紹。
- 演化搜尋（選配，僅使用者點名或於步驟清單確認加掛時讀）：讀 `references/autoresearch.md`。當前對話即 Lead，依環境自動適配 Alma 多模型看板或原生 `git worktree`，不綁定單一 AI 工具。

上游技能（grill-with-docs、improve-codebase-architecture 與 pstack 的六支）已隨本倉庫一起安裝，不需要另外下載。`upstream` 裡若有缺的路徑，先告訴使用者哪幾支沒裝到，然後立刻用本機文件繼續，不要自己下載。

工作區不乾淨，且這一步要改程式碼：先切新分支。

## 完成

清單裡的每一步都達到它那份材料寫明的完成標準。安全底線、真機校驗和高風險命令只按當前開啟的那份 reference 執行。

kele 只新建或維護 `docs/specs/`、`docs/out-of-scope/`、`docs/adr/`、`docs/deployment-guide.md`、`docs/autoresearch.md`（僅於確認注入演化搜尋時；啟用 Alma Autopilot 時可按需附帶 `program.md`），以及根目錄的 `AGENTS.md` 和 `CLAUDE.md`；架構或梳理專案時，可清理倉庫已有各 AI 工具規則 md 檔案中的冗餘內容（保留檔案與程式碼看不出來的隱性資訊）；初始化或設定 Hooks 防護欄時，只合並追加當前實際使用 AI 工具的 hook 設定與腳本。AI 工具是 Antigravity 時，這一家的註解 hook 是工作區 `.agents/hooks.json`。嚴禁刪除使用者倉庫原有的 `README.md` 或其他已有文件。

一步失敗就撤回該步。已經完成的留下，然後停。跳過不是失敗。

做完就停。不改清單以外的程式碼。例外入口直接改的，改完也停。

合規自動提交 Git：只要本輪在已有 Git 倉庫的專案內產生了任何有效改動（含程式碼、文件或設定），且全數合規——驗證與測試通過、無未過門禁、未夾帶 `.env`、金鑰、憑據、盲測資料或無關檔案——收尾前直接只暫存本輪改動檔案並執行 `git commit`，不必再詢問使用者；不自動執行 `git init`，也不在未經確認時直接 `git push` 或強推遠端。任一合規條件未達標時禁止提交，停下說明原因。

本輪改過程式碼，或本輪交出了計畫：這不是第 7 步。停之前只讀 `references/sandbox-prompt.md`，按它在回覆最末尾輸出給 grokbot 的沙盒提示詞。不裝 hook。還在追問、清單沒確認、計畫沒寫出來、改動已全部撤回，或只核對了文件：不讀這一份，也不輸出。單獨點名生成剛剛的任務的提示詞時，不受這一句限制。
