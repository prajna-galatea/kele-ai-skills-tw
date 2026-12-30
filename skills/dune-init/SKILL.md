---
name: dune-init
description: 使用者點名 dune-init 時才執行。初始化時用官方語法解析器按區間刪掉註解和單獨成句的說明字串，並留下寫明改法的檢查。同一檢查只接到當前實際使用的 Agent 結束 hook 上，再加 git pre-commit，不為沒用到的 Agent 補 hook。結束 hook 只追問本輪新出現的註解，同一條只一次，不用沒被 gitignore 排除的存量檔案反覆追問。空專案或新建後端接入 1 個官方 Lint；老專案預設只列出存量命中，使用者要求清零時才按模組分批改。
disable-model-invocation: true
---

# dune-init

只在使用者明確叫 `dune-init` 時執行。做完就停，不順手改業務。

日常開發中，不要為了通過檢查而放寬或修改已有 Lint 規則。只有使用者再次叫 dune-init 追加規則時，才改規則檔案。

兩種呼叫：

- 初始化：原始碼裡不再有註解。空專案或新建後端同時開啟高風險 API 和目錄邊界。
- 加規則：使用者用一句話指出反覆寫錯的坑，把它寫進現有 Lint。

完成只看兩件事：動過的檔案能被原來的語法解析器再解析一次，專案原來的建置仍然通過。做不到就撤回這一步。

## 動手前

工作區不乾淨就先切新分支。先跑通專案已經在用的建置。建置本來就失敗就停，把失敗告訴使用者。

已有 Lint 和目錄保持原樣，只追加。不升級大版本，不新增第二份設定，不搬目錄，不改相依目錄、生成物和壓縮產物。若原建置命令耗時極長（如完整移動端打包），分批階段可先做語法與型別復解析，收尾再統一跑建置。

## 初始化

沒有註解是這一次必須做完的。

存量命中預設先列出清單，不擅自改已有檔案。使用者在指令裡要求清零存量技術債或清理舊程式碼時，按模組分批改掉命中點，每批驗建置，失敗就撤回該批。

空專案，或使用者指定在現有專案旁新建的後端目錄：接入該語言 1 個官方原生 Lint（JS/TS 用 ESLint，Python 用 Ruff，Go 用 golangci-lint），在新目錄裡開啟高風險 API 和目錄邊界。檢查命令序列跑這個官方 Lint 和註解檢查。已有程式碼且還沒裝 Lint 的老專案：不要為了高風險 API 或目錄邊界新裝 Lint。新建目錄沒有點名舊目錄時，舊目錄的註解和原有 Lint 保持不動。

### 刪註解

用該語言的官方詞法或語法介面找出註解的位元組區間，從原檔案裡刪掉這些區間。其他位元組保持不動。禁止用正則、整行替換或整檔案重排來刪註解。

這些區間留下，刪掉會改變編譯結果：

- 首行 shebang
- Python 第 1 或第 2 行的編碼宣告
- Go 的 `//go:`、`//+build`、`//export`、`//line`，以及緊挨 `import "C"` 前面的 cgo 前言
- TypeScript 的 `/// <reference`

每個檔案刪完，立刻用同一解析器再解析。失敗就還原該檔案。按目錄分批，每批之後編譯這一批碰到的包。全部完成後跑一次原來的建置。建置失敗就撤回最後一批，不手工改邏輯。

然後留一個短檢查，分類方式與刪除時相同。可刪註解，或下面說的單獨成句字串，都失敗。錯誤訊息文案固定為：禁止用註解解釋臨時補丁或提醒下一個 Agent，請通過命名、型別或測試表達意圖並直接修復根因。掛到已有的檢查命令上；空專案則掛到上面的序列命令上。這個檢查若放在會被 `go build ./...` 編進去的目錄，第一行保持 `//go:build ignore`，用 `go run -tags ignore` 執行。只留一條需要人記得去跑的命令不夠，按「寫完必須檢查」掛上 hook。

用倉庫裡真實含有 `https://` 或 `#` 顏色的檔案確認這些字元還在。

- Go：`go/parser` 取註解區間，跳過上面的編譯指令，從後往前刪位元組，再 `ParseFile`。
- Python：`tokenize` 只刪除 `#` 註解，它不把三引號當註解。再用 `ast` 刪除單獨成句的字串，包括模組、類、函式的文件字串，以及函式體裡丟掉的 `"""說明"""`。賦給變數、傳入引數、作為返回值的字串保留。刪完用 `compile` 複核。
- JS/TS：用專案裡已經安裝的 TypeScript 或 Babel 取註解區間，從後往前刪原文，再解析。不要使用 `removeComments: true`。JSX/TSX 中的 `{/* ... */}` 需連同外層空 `{}` 一併移除。單獨成句、結果被丟掉的字串同樣刪除。專案沒有解析器就不刪這一語言，並說明缺解析器。空專案或新建後端要先裝上該語言的官方 Lint，解析器隨它而來，再刪註解。空專案同時開啟未使用變數規則，避免把說明存進一個不用的名字。
- 其他語言：只用標準庫詞法器按區間刪。沒有詞法器就跳過該語言並說明。

### 高風險 API

預設只准備這三類，例外目錄之外才算違規：

- `eval`、`exec`、`new Function`
- 把錯誤扔掉：`except: pass`、空 `catch`、顯式丟掉的 `err`
- 用來拖時間的 `sleep`、`time.Sleep`

例外目錄用倉庫裡已經負責底層封裝的目錄。空專案或新建後端沒有這種目錄時，建一個名字能看懂的目錄作為唯一例外。

用官方 Lint 裡對應的現成規則，錯誤訊息文案寫明應該改成哪種寫法。已有程式碼先列出例外目錄之外的命中。未要求清零時不改這些呼叫，也不把檢查設為失敗。要求清零時按模組分批改，改完再設為失敗。不要把業務程式碼搬進新建目錄來換通過。

### 目錄邊界

一對目錄只在它們本來就互不引用時才加規則。規則只有一條：任何一邊 import 另一邊都失敗。繼續用現有目錄名。空專案或新建後端只建兩個名字本身能說明職責的目錄，並用剛接入的官方 Lint 開啟這條規則。

先數兩邊的 import。有一邊已經在引用，就不要加規則，也不要搬程式碼。需要互相呼叫的兩層不是這一對。已有程式碼且沒有匯入檢查時，不要手寫掃描器。

## 寫完必須檢查

編輯器紅線不會替 Agent 跑這條註解檢查。檢查腳本是本技能目錄下的 `scripts/check_comments.py`。在目標倉庫根目錄執行：先 `python3`，退出碼 127 再用 `python`。不寫 bash 腳本，也不要再包一層把輸出改成追問。已有設定只追加，不覆蓋別的鍵。檢查還沒在當前改動上跑通時，不要先裝會攔住所有後續修改的 hook。

不帶引數時，只看 `git diff` 的新增行和未追蹤原始檔，給初始化當次確認用。有命中就帶上那句固定報錯和位置，退出碼非零。

結束 hook 不得因為「沒被 gitignore 排除、但本來就有註解」反覆追問。那些檔案不是這一輪要改的。`.gitignore` 能匹配的檔案不查，包括已經追蹤、後來才寫進 gitignore 的檔案。專案內安裝或同步進來的技能目錄（`.agents/skills/`、`.cursor/skills/`、`.claude/skills/`）一律跳過，無論是獨立檢查腳本還是 hook 都不把技能副本報成業務註解。

hook 命令直接呼叫該腳本。可以加上 `--hook cursor|claude|codex|copilot|gemini|antigravity`。沒加時，只要是 hook 把它拉起來的（標準輸入是 hook 事件，或程序帶有 hook 環境），腳本也按同樣的規則處理。因此技能更新之後，已經指向這份腳本的舊 hook 會停掉反覆提示，不必為這件事重跑 dune-init。只有 hook 呼叫的是複製進專案裡的舊腳本時，才需要再跑一次，把命令改回技能目錄裡的這份檔案。

- 對話一開始把當時的命中記進 `.git`。Cursor 再掛 `sessionStart` 和 `beforeSubmitPrompt`，Claude Code 再掛 `SessionStart` 和 `UserPromptSubmit`，Antigravity 再掛 `SessionStart` 和 `PreInvocation`。這些事件只記錄，輸出 `{}`，退出碼 0。
- 結束時只追問這份記錄之後新出現的命中，同一條只追問一次。Cursor 的 `loop_count` 大於 0，Claude Code、Codex 的 `stop_hook_active` 為真，或 Antigravity 的 `continuationActive` 為真、`executionNum` 大於 0，輸出 `{}`。子代理若帶了 `modified_files`，只看這些路徑。Antigravity 用 `rootConversationId` 把子代理和主對話算成同一次。
- 結束事件到達時還沒有記錄：只把當前命中記下來並放行，不用整棵工作區裡的存量註解開追問。
- 認不出的事件、被中止的回合、腳本異常：輸出 `{}`，退出碼 0。

各家結束時的返回不能混用，用錯就等於放行。下面按家列出的寫法，只在該家真的用到時才套用。Cursor、Claude Code、Codex、Copilot、Gemini、Antigravity、Windsurf 裡沒用到的不要寫。Antigravity 不是 Gemini CLI，不要套 `.gemini/settings.json` 或 `decision: deny`。Antigravity 也不讀 `.cursor/hooks.json`。工作區 `.agents/skills/dune-init` 若還把註解檢查寫進 `.cursor/hooks.json`，以本檔案為準。

- Cursor：`.cursor/hooks.json` 的 `stop`、`subagentStop`，再加上面兩個記錄事件。追問時退出碼 0，標準輸出 `{"followup_message":"..."}`。非零退出預設放行。
- Claude Code：`.claude/settings.json` 的 `Stop`、`SubagentStop`，再加兩個記錄事件。追問時退出碼 0，標準輸出 `{"decision":"block","reason":"..."}`。不要輸出 `continue: false`，那會直接結束。
- Codex：`.codex/hooks.json` 的 `Stop` 和 `SubagentStop`。輸出與 Claude Code 相同。不要輸出 `continue: false`。沒有對話開始事件時，靠「第一次只記錄」避免反覆追問。專案 hook 要等使用者在 `/hooks` 裡信任之後才會跑。
- Copilot：`.github/hooks/dune-comments.json`，`version` 為 1，事件 `agentStop` 和 `subagentStop`。追問時退出碼 0，標準輸出只放一個 `{"decision":"block","reason":"..."}`。這裡的退出碼 2 不會逼它繼續。雲端任務還要寫 `bash` 欄位，內容與 `command` 相同。
- Gemini CLI：`.gemini/settings.json` 的 `hooks.AfterAgent`。追問時退出碼 0，標準輸出只放 `{"decision":"deny","reason":"..."}`。不要輸出 `continue: false`，那會停下且不重試。其他非零退出只當警告。
- Antigravity：`.agents/hooks.json`（App、CLI、IDE 同一份工作區檔案）。`SessionStart` 和 `PreInvocation` 只記錄。`Stop` 追問時退出碼 0，標準輸出只放 `{"decision":"continue","reason":"..."}`。這三項的命令直接寫在事件陣列裡，不要再套一層 `hooks`。`continuationActive` 為真或 `executionNum` 大於 0 時輸出 `{}`。`terminationReason` 為 `USER_CANCELED` 或 `ERROR` 時輸出 `{}`。`fullyIdle` 為 false 時仍然追問，很多回合只有這一次 `Stop`。不要輸出 `followup_message`，也不要 `decision` 為 `deny` 或 `block`，那些值會直接停掉。非零退出同樣直接停掉。Windows 上命令只能是一條 `python "<本技能 scripts/check_comments.py 的絕對路徑>" --hook antigravity`。不要寫 `python3 || python`，不要用單引號。不要指到專案裡只認識 Cursor 的舊腳本，那種腳本不會輸出 `continue`。IDE 1.107.0（關於頁 2.0.x）在 Windows 上不會啟動這份檔案裡的命令，寫對也不跑，需要更新 IDE。CLI 還會讀 `%USERPROFILE%\.gemini\config\hooks.json`，工作區檔案沒有被執行時把同一 hook 合併進去，然後完全退出再開。
- Windsurf：`.windsurf/hooks.json` 的 `pre_write_code`。只看即將寫入的那份內容，不要掃倉庫裡其他沒被 gitignore 排除的檔案。新增內容裡有註解時退出碼 2，原因寫到標準錯誤。退出碼 0 放行，其他退出碼也放行。

提交 hook 用同一腳本的 `--pre-commit`，只看 `git diff --cached` 的新增行。沒進暫存區的未追蹤檔案不算，一個沒寫進 gitignore 的草稿不能擋住所有提交。已有 hook 就追加，不要換掉原來的 hooks 路徑。命中時用非零退出碼拒絕提交，不跑完整建置。結束 hook 只追問一次，所以這道提交 hook 必須有。

## 把一句話寫進 Lint

1. 在已經在用的 Lint 裡追加一條規則。還沒有 Lint 的空專案，先按初始化接入那 1 個官方 Lint，再追加。錯誤訊息文案寫清錯在哪裡、應該改成什麼。
2. 放一個最小違規樣本，確認輸出就是這句文案，然後刪掉樣本。
3. 跑原來的建置。
4. 倉庫裡已有的同類寫法先列出清單。使用者要求清零存量技術債或清理舊程式碼時，按模組分批改掉，每批驗建置。未要求時不改那些檔案，也不放寬已有規則。
