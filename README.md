# GSC 表單自動提交工具

自動提交 [Good Smile Company 商品化・再販期望表單](https://docs.google.com/forms/d/e/1FAIpQLSfWY7MzhH3u6RPrJa7ibL_QAmC6DWhGPAlgqL03sTRyPg_-ng/viewform)，支援多帳號、每天定時執行。

---

## 📁 檔案說明

```
Auto-Form/
├── submit_form.py          # 主程式
├── submissions.json        # 想提交的商品清單
├── emails.json             # 你的帳號清單（自己建立，不會上傳 GitHub）
├── emails.example.json     # 帳號格式範例
└── README.md
```

---

## 🚀 快速開始

### 第一步：安裝依賴

```bash
pip install requests
```

### 第二步：建立 emails.json

複製範例檔並填入你的帳號：

```bash
cp emails.example.json emails.json
```

打開 `emails.json` 填入帳號：

```json
[
  "你的帳號@gmail.com",
  "你的第二個帳號@gmail.com"
]
```

> `emails.json` 已加入 `.gitignore`，不會被上傳到 GitHub。

### 第三步：編輯 submissions.json

填入你想提交的商品，可以同時混合「再販期望」和「新商品化期望」：

**再販期望格式：**
```json
{
  "type": "再販期望",
  "category": "玩偶",
  "product_number": "",
  "product_name": "商品名稱",
  "comment": ""
}
```

**新商品化期望格式：**
```json
{
  "type": "新商品化期望",
  "category": "玩偶",
  "series_name": "作品名稱",
  "character_name": "角色名稱",
  "comment": ""
}
```

`category` 可填入的值：
`黏土人` / `黏土娃` / `figma` / `比例模型` / `POP UP PARADE` / `組裝模型` / `Mecha Smile` / `玩偶` / `其他`

`product_number` 和 `comment` 為選填，可以留空 `""`。

### 第四步：執行

```bash
python submit_form.py
```

---

## 🔍 確認提交成功

加上 `--debug` 參數，會把每筆提交的回應 HTML 存到資料夾：

```bash
python submit_form.py --debug
```

用瀏覽器開啟 `debug_*/` 裡的 `.html` 檔，看到「**感謝您的填寫**」就代表成功。

---

## ⏰ 設定每天自動執行

### macOS / Linux

```bash
crontab -e
```

加入以下這行（路徑換成你自己的）：

```
0 9 * * * cd /Users/你的名字/Desktop/project/Auto-Form && python submit_form.py >> log.txt 2>&1
```

每天早上 **9:00** 自動執行，結果記錄在 `log.txt`。

確認設定成功：
```bash
crontab -l
```

### Windows

使用「工作排程器」（Task Scheduler）：
1. 搜尋「工作排程器」→ 建立基本工作
2. 觸發程序：每天、設定時間
3. 動作：啟動程式 → `python`，引數：`submit_form.py`，起始位置：資料夾路徑

---

## ⚠️ 注意事項

- **表單關閉時**會自動偵測並跳過
- **電腦需要開著**，crontab 在關機或睡眠時不會執行
- `product_number` 只有再販期望的黏土人或 figma 才需要填，其他留空即可
