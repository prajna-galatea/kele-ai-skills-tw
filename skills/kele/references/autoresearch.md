# 演化搜尋（Autoresearch）工作流

把「開放式最佳化」轉成可驗證、可重現、防作弊、防過擬合的世代演化閉環：安全題本 → 獨立 worktree 並行正交突變 → 獨立盲審 → 確定性裁判 Keep-or-Revert → 失敗錯題提取 → 收斂停手。

適用專案：演算法與量化策略、效能調校、搜尋排序、Prompt／Eval 評測、編譯與查詢最佳化、模型訓練等**寫得出確定性評測命令**的專案。一般純增刪改查（CRUD）頁面或無客觀量化指標的任務不套用本流程。

觸發時機（其餘情況絕不載入）：
- 明確點名導入、注入或啟動演化搜尋／autoresearch（例如 `/kele 導入演化搜尋`、`/kele 注入 autoresearch`）：獨立例外入口，只執行這一份，不健檢、不出步驟清單，嚴禁拉起需求、架構、安全、測試、運維、索引這 6 步全流程。
- 一般 `/kele` 健檢確認步驟清單時，使用者勾選加掛「演化搜尋（選配）」：做到這一步才讀這一份。

## 1. Lead 無綁定原則（在哪裡導入，就在哪裡當 Lead）

**目前對話就是 Lead（總指揮與確定性總裁判）。** 無論使用者在哪一個代理人或編輯器裡呼叫 `/kele`（Antigravity、Claude Code、Codex、Cursor、Gemini CLI、Alma Chat、Herdr、OpenCode、Pi、OMP、Windsurf 或任何其他工具），皆由當前對話直接擔任 Lead，絕不綁定或強迫切換至特定廠商。

- **Lead 的兩項專屬職責**：
  1. **發題與護欄**：控管安全題本、拆出正交突變方向、驗收各分支 `git diff` 未越權、觸發獨立盲審。
  2. **確定性裁判**：親自執行評測命令計分、執行 Keep-or-Revert、產出下一代錯題本並決定是否收斂停手。
- **Lead 嚴禁越線**：不直接替選手寫候選實作（除非降級為單代理依序 worktree 模式），也不把留存盲測集（Holdout / OOS）洩漏給任何選手。
- **隨時可抽換 Lead**：所有演化規則、目標函數、紅線、排程識別碼與世代紀錄統一寫在專案的 `docs/autoresearch.md`。日後換任何別家代理人開啟這個專案，只要讀這一份就能無縫接手當 Lead。

## 2. 排程後端自動適配（不依賴單一工具）

先探測本機環境，依實際能力二選一，缺單一工具時自動降級，絕不卡死：

### 路線 A：Alma 異質多模型排程（本機有 `alma` CLI 且服務可用時優先）

1. **唯讀探測**：確認 `alma`（或 `~/.local/bin/alma`）可執行，並跑 `alma project list` 與 `alma models` 核對真實模型 ID。嚴禁編造或猜測模型名稱。
2. **跨代理綁定 Lead**：
   - 若環境變數 `$ALMA_THREAD_ID` 或 `$HERDR_PANE_ID` 非空，直接以目前執行緒當 Lead。
   - 若目前在外部代理人（如 Antigravity、Claude Code、Codex、Cursor、Gemini CLI 等），一次性建立專案與主控執行緒：
     - `alma project create <專案名> --path <專案根目錄>`
     - `alma thread create "<專案名> Lead 總指揮" --project <projectId>` 取得 `alma:<threadId>`
     - 執行 `alma lead start --lead alma:<threadId> --goal "<演化目標>"`。後續所有 `alma lead` 指令一律帶 `--lead alma:<threadId>`，讓任何外部代理人都能當 Lead，同時讓使用者在 Alma 畫面即時監看。
3. **看板與獨立 worktree 並行**：
   - 建看板：`alma board new "<專案名> 演化擂台" --cwd <根目錄> --worktrees --parallel 3`（若加 `--project` 會寫入 `.alma/boards.json`，需先確認進 Git 或寫進 `.gitignore`）。
   - 派異質多模型選手：以 `alma board add <board> "<標題>" --agent <代理> --model <實機核對模型ID> --run --body "<安全題本>"` 並行開跑，再用 `alma lead attach --lead alma:<threadId> herdr:<pane>` 掛入總指揮監控並以 `alma lead wait` 等收卷。
   - 若新開對話卡在資料夾信任提示，停下回報並依使用者指示處理，再以 `alma board run <card> --pane <pane>` 接續。
4. **選用加強**：
   - 需要固定兵籍與常備軍令時，搭配 `alma legion init`、`alma legion orders --base local --worktrees on --push-main off --ask-only on`、`alma legion objectives "<驗證命令>"`。
   - 需要無人值守單目標自動實驗時，依 `docs/autoresearch.md` 按需產出 Karpathy 風格 `program.md`，銜接 `alma board import-program`、`alma board check` 與 `alma board land`。
5. **獨立盲審**：使用 `alma lead spawn --lead alma:<threadId> --agent alma --isolated "<盲審標題>" --file -`（無記憶、無上下文污染）逐檔審計。

### 路線 B：原生通用排程（無 Alma 或使用者不啟用 Alma 時）

1. **原生子代理＋`git worktree`**：若目前使用的 AI 工具具備子代理或並行工作能力，Lead 先為每個候選建立隔離 worktree（例如 `git worktree add ../<專案>-evo-<世代>-<代號> -b evo/<世代>-<代號>`），只把 worktree 路徑與安全題本交給各子代理並行實作。
2. **單代理依序 `git worktree`**：若目前使用的 AI 工具不支援子代理，仍嚴格為每個候選建立獨立 `git worktree` 分支逐一實作與驗證，避免候選互相污染。
3. **獨立盲審**：派無先前開發上下文的新子代理（僅提供介面、紅線與 `git diff`）搭配靜態檢查腳本把關；無子代理時，由 Lead 切出獨立審計檢查清單逐條核對並附上命令證據。

## 3. 注入前先讀倉庫並互動確認

禁止編造路徑、指標或命令。注入前先掃描真實倉庫：找出現有驗證命令、測試／評測／回測入口、可突變的演算法或策略目錄、嚴禁修改的核心引擎或評測器目錄、既有盲測或資料切分規則，以及本機 `alma` 可用狀態。

確認範圍與規則時，優先呼叫目前使用的 AI 工具互動提問工具（Cursor `AskQuestion`、Claude Code `AskUserQuestion`、Gemini CLI `ask_user`、Antigravity 互動提問面板），彈出選項卡片並把推薦預設放第一項；僅在純命令列環境降級為純文字提問。核准後再寫檔案：

1. **最佳化目標與 Keep-or-Revert 門檻**：確認主目標指標（例如盈虧比、準確率、延遲 p95）與不可退讓護欄（例如最大回撤嚴格降低、正確率不退步、成本不超標）。
2. **突變邊界與紅線**：確認每輪可修改的檔案／目錄（Editable Scope）、嚴禁選手觸碰的評測器／引擎／測試與留存盲測集（Protected & Holdout Scope），以及複雜度上限與防作弊規則。
3. **排程模式與陣容**：依探測結果確認採用「路線 A：Alma 異質多模型看板（有 `alma` 時推薦）」或「路線 B：原生子代理／`git worktree`」，並鎖定每代並行數（預設 2–3 路）與世代上限（預設 2–3 代）。
4. **執行節奏**：確認本輪「先注入 `docs/autoresearch.md` 並驗證基線後停下」，或「注入完成後立即啟動第 1 世代演化搜尋」。

## 4. 注入專案契約檔（`docs/autoresearch.md` 與根索引）

核准後，在目標專案新建或更新 `docs/autoresearch.md`，所有路徑與命令必須來自真實倉庫：

1. **Lead 與排程設定**：註明「目前執行演化搜尋的對話即 Lead，可隨時抽換為任何代理人」；寫明排程後端（Alma Project / Lead Thread Ref / Board ID 或原生 `git worktree`）、每代並行數與世代上限。
2. **目標函數與 Keep-or-Revert 規則**：寫明基線數據、晉級必過條件（護欄＋主指標）、平手排序規則與收斂停手條件。
3. **突變邊界與四條紅線**：
   - 允許修改的介面與檔案範圍（Editable Scope）及複雜度上限。
   - 嚴禁選手修改的核心引擎、評測器、測試檔與外部相依邊界（Protected Scope）。
   - 禁止作弊：禁止未來函數／資料洩漏（Look-ahead / Data leakage）、禁止針對特定日期或單一測試案例寫死補丁、禁止放寬斷言或偽造輸出。
   - 盲測隔離（專案有 Holdout / OOS 時必填）：研發迭代期嚴禁讀取盲測資料或啟用解鎖旗標，必要時以審計日誌不存在作為零外洩證據。
4. **確定性驗證、評測與錯題本命令**：貼出專案真實可執行命令（全部要求退出碼 `0`，失敗非零退出）。
5. **選手分工與正交突變原則**：寫明各路角色或模型陣容，要求每代提出假設截然不同的正交方向，避免只微調單一常數。
6. **世代演化紀錄表（Generation Ledger）**：以固定欄位表格記錄每一代的基準、候選、關鍵指標前後對比、盲審結果、晉級或歸檔路徑與新錯題摘要，讓日後換任何代理人都能秒接手。
7. **收斂後最終盲測與交接（選用）**：寫明一次性 Holdout / OOS 驗收標準，以及通過後是否接續定時巡檢（如 `alma cron`）。

同步更新目標專案既有的 `AGENTS.md` / `CLAUDE.md`（遵守 `references/progressive.md`）：只補上 `docs/autoresearch.md` 的檔案路徑與程式碼看不出來的關鍵紅線（例如研發期零盲測讀取），不貼工作流長文，不為沒用到的工具新建規則檔。

僅當使用者明確要求啟用 Alma Autopilot（`alma board import-program`）時，才額外依 `docs/autoresearch.md` 產出精簡版 `program.md`。

## 5. 世代演化 5 步閉環（開跑時遵守）

每一世代（Generation `g`）嚴格走完以下 5 步：

1. **基線驗證與安全題本**：先對當代冠軍執行驗證命令、評測命令與錯題／失敗案例提取，確認退出碼 `0` 且基線可重現。安全題本只附介面契約、當代冠軍實作、當代錯題本與上代對照表，嚴禁夾帶盲測集。
2. **N 路正交突變（隔離 worktree）**：針對當代錯題本結構性原因，拆出 2–3 條彼此正交的突變方向，在獨立 worktree 並行實作；每位選手交卷前須自行通過專案驗證命令。
3. **越權檢查與獨立盲審**：選手交卷後，Lead 先查各 worktree 的 `git diff --stat`，確認未觸碰 Protected Scope 或盲測資料，再派獨立盲審員檢查是否含資料洩漏／未來函數、硬編碼補丁、複雜度超標或繞過驗證。不通過就打回原分支修正，不進入計分。
4. **確定性裁判與 Keep-or-Revert**：Lead 把合格候選收攏至評測分支，親自執行同一條確定性評測命令同台比較「上代冠軍 vs 本代合格候選」。
   - 僅同時滿足護欄且嚴格超越上代冠軍者晉級，開 PR 或合併進目標分支；未晉級與落敗候選歸檔（或 revert 並留紀錄）。
   - 對新冠軍跑一次錯題／失敗案例提取，更新 `docs/autoresearch.md` 的世代演化紀錄表。
5. **收斂停手與一次性盲測**：達到世代上限，或整代無人通過 Keep-or-Revert 門檻／改善微乎其微，立刻宣告收斂停手，不硬刷參數。若有留存盲測集，於停手後才做一次性最終驗收，絕不拿盲測結果回頭調參。

## 6. 完成

- 目標專案已有 `docs/autoresearch.md`，且內含真實路徑、真實命令、明確突變邊界與 Keep-or-Revert 規則，不綁定單一 AI 工具。
- 專案既有的 `AGENTS.md` / `CLAUDE.md` 已索引 `docs/autoresearch.md`。
- 專案驗證與評測基線命令已實測跑通（退出碼 `0`），並在回覆裡給出命令、退出碼與關鍵輸出原文；若有盲測鎖，已確認審計日誌為零存取。
- 若本輪已執行演化世代，回覆給出一張精簡對照表（上代冠軍 vs 本代候選指標、盲審結論、晉級或歸檔狀態、是否收斂），以及清理或同步後的 worktree 狀態。

任一步驗證失敗或發生越權修改：撤回該步改動並停下說明，絕不放寬評測斷言換取通過。
