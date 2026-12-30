# GLOSSARY.md 格式

## 結構

```md
# {上下文名稱}

{一兩句：這個上下文是什麼、為什麼存在。}

## 用語

**Order**：
{一兩句描述這個詞}
_避免_：Purchase、transaction

**Invoice**：
向 **Customer** 請款的單據，在一個 **Order** 送達之後發出。
_避免_：Bill、payment request

**Customer**：
下 **Order** 的個人或組織。
_避免_：Client、buyer、account
```

## 規則

- **要有主張。** 同一個概念有好幾個詞的時候，挑最好的一個，其他列在 `_避免_` 下面。
- **定義要緊。** 最多一兩句。定義它「是什麼」，不是它「做什麼」。
- **定義裡提到另一個詞就粗體。** 寫成 `**Order**`，再用前後的句子說明兩者的關係。
- **只收這個上下文特有的詞。** 一般程式概念（逾時、錯誤類型、工具函式的慣用寫法）不收，即使專案用得很多。收一個詞之前先問：這是這個上下文獨有的概念，還是一般的程式概念？只有前者該收。
- **自然成群就分小標題**。所有詞都屬於同一塊就平鋪直敘沒關係。

## 單一上下文與多上下文的儲存庫

**單一上下文（大部分的儲存庫）**：根目錄一份 `GLOSSARY.md`。

**多上下文**：根目錄放一份 `GLOSSARY-MAP.md`，列出有哪些上下文、住在哪、彼此怎麼關聯：

```md
# 詞彙表地圖

## 上下文

- [Ordering](./src/ordering/GLOSSARY.md)：接收並追蹤客戶訂單
- [Billing](./src/billing/GLOSSARY.md)：產生請款單並處理付款
- [Fulfillment](./src/fulfillment/GLOSSARY.md)：管理倉庫撿貨與出貨

## 關係

- **Ordering → Fulfillment**：Ordering 發出 `OrderPlaced` 事件；Fulfillment 消費它開始撿貨
- **Fulfillment → Billing**：Fulfillment 發出 `ShipmentDispatched` 事件；Billing 消費它產生請款單
- **Ordering ↔ Billing**：共用 `CustomerId` 和 `Money` 兩個型別
```

這支技能自己判斷是哪一種：

- 有 `GLOSSARY-MAP.md`：讀它找出有哪些上下文。
- 根目錄只有 `GLOSSARY.md`：單一上下文。
- 兩個都沒有：第一個詞談定時，才在根目錄建立 `GLOSSARY.md`。

有多個上下文時，判斷現在這個題目屬於哪一個；看不出來就問。
