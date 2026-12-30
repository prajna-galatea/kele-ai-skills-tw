# 領域模型（domain-modeling）

> 譯自 Matt Pocock 的 `domain-modeling` 技能。

在設計的過程中，主動把專案的領域模型整理清楚。這是**主動**的那一面：挑戰用詞、編造邊界情境，一有用語或決策成形就立刻寫進詞彙表和紀錄。（只是「讀 `GLOSSARY.md` 拿詞彙」不算這支技能，那是任何技能都能有的習慣；這支技能是在改變模型，不只是使用模型。）

## 檔案結構

大部分的儲存庫只有一個 [bounded context](https://martinfowler.com/bliki/BoundedContext.html)（DDD 的界線上下文）：

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

如果根目錄有 `GLOSSARY-MAP.md`，代表這個儲存庫有好幾個上下文，那份地圖會指出每個上下文住在哪裡：

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← 跨系統的決策
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← 這個上下文的決策
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

**檔案等到真的要用才建**：有東西可寫才建立。還沒有 `GLOSSARY.md`，就在第一個詞談定的時候建；還沒有 `docs/adr/`，就在第一個 ADR 需要的時候建。

## 對話進行中

### 跟詞彙表對照

使用者用到一個跟 `GLOSSARY.md` 裡既有講法衝突的詞，當場指出來：「你的詞彙表把 cancellation 定義成 X，但你現在說的好像是 Y，是哪一個？」

### 把糊掉的講法磨精確

使用者用了模稜兩可、一詞多義的講法，提一個精確的正式用語：「你說的 account，是指 Customer 還是 User？那是兩個東西。」

### 把通用名詞加上主人

一個通用名詞（action、event、status、type）在同一個上下文裡會指到兩個東西時，用擁有它的概念來限定：叫 **Message Action**，不要只叫 **Action**。跨上下文的時候不必加，因為上下文本身就已經限定好了。

### 拿具體情境來試

在談領域裡的關係時，編幾個具體情境去壓它，逼使用者把概念之間的界線講精確。

### 跟程式碼對照

使用者說「某件事是怎麼運作的」時，去核對程式碼是否同意。發現矛盾就提出來：「你的程式碼取消的是整張 Order，但你剛才說可以部分取消，哪個才對？」

### 當場更新 GLOSSARY.md

一個詞談定了，就當場更新 `GLOSSARY.md`，不要累積。格式照 [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md)。

`GLOSSARY.md` 完全不放實作細節。它不是規格、不是草稿紙、也不是實作決策的倉庫，它就是一本詞彙表。

### ADR 要省著提

只有下面三個條件同時成立，才提議寫一份 ADR：

1. **事後很難反悔**：之後改變主意的代價不小。
2. **沒寫下來會意外**：後人看到程式碼會想「當初為什麼要這樣做？」
3. **是認真權衡過的**：確實有其他選擇，而且是為了具體的理由挑了現在這個。

三個裡缺一個就跳過。格式照 [ADR-FORMAT.md](./ADR-FORMAT.md)。
