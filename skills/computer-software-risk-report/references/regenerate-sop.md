# 重新產生已安裝軟體資安清單

範圍：在 macOS 或 Windows 上以 computer-software-risk-report skill 重新收集快照，產生下一版清單報告。

| 檔案 | 位置 |
| --- | --- |
| macOS 收集腳本 | `<skill>/scripts/collect-macos.zsh` |
| Windows 收集腳本 | `<skill>/scripts/collect-windows.ps1` |
| 報告範本 | `<skill>/references/report-template.md` |
| 線上查詢規則 | `<skill>/references/risk-rules.md` |

以下指令中的代號請換成實際值：

| 代號 | 換成 |
| --- | --- |
| `<skill>` | computer-software-risk-report skill 資料夾的實際位置 |
| `<folder>` | 報告資料夾 |
| `<snapshot-folder>` | 快照資料夾：在 factory、manager 或 helper run 中為該 run 的 `_snapshots/`，其他情況與 `<folder>` 相同 |
| `<cache-folder>` | 線上查詢的專屬快取：在 run 中為該 run 的 `cache/`，其他情況為 `<folder>/cache/` |
| `<brew-prefix>` | Homebrew 安裝位置：Apple Silicon 為 `/opt/homebrew`，Intel 為 `/usr/local` |
| `<brew-cache>` | Homebrew 預設快取，通常為 `~/Library/Caches/Homebrew` |
| `<alias>` | 機器代號，與上一版報告開頭的機器代號相同 |
| `<date>` | 今天日期，格式 `YYYY-MM-DD` |
| `<N>` | 上一版版本號加 1 |

## macOS

> macOS 升級後第一次執行任何 brew 指令會下載 Homebrew 套件索引；本 SOP 的指令都不執行 brew。

### 1. 記錄 Homebrew 安裝清單與預設快取

```bash
{ find <brew-prefix>/Cellar <brew-prefix>/Caskroom -maxdepth 3 -exec stat -f '%m %N' {} +; find <brew-cache> -exec stat -f '%m %z %N' {} +; } | sort | shasum
```

結果：一行雜湊值，記下供步驟 3 與步驟 7 比對。

> 步驟 1 到步驟 7 之間自行執行 brew 指令會改變雜湊值。

### 2. 收集快照

```bash
zsh -f <skill>/scripts/collect-macos.zsh <snapshot-folder>/<alias>-inventory-<date>-v<N>.json <alias>
```

結果：終端機最後一行為 `collect-macos: done: <項目數> items from <來源數> sources`，此行輸出在標準錯誤。

> 輸出檔已存在時腳本停止且不覆寫，請改用下一個版本號。

### 3. 確認收集未改變 Homebrew

```bash
{ find <brew-prefix>/Cellar <brew-prefix>/Caskroom -maxdepth 3 -exec stat -f '%m %N' {} +; find <brew-cache> -exec stat -f '%m %z %N' {} +; } | sort | shasum
```

結果：與步驟 1 相同的雜湊值。

### 4. 確認快照為合法 JSON

```bash
osascript -l JavaScript -e 'function run(a){ObjC.import("Foundation");JSON.parse($.NSString.stringWithContentsOfFileEncodingError(a[0],$.NSUTF8StringEncoding,null).js);return "OK"}' <snapshot-folder>/<alias>-inventory-<date>-v<N>.json
```

結果：`OK`。

### 5. 產生報告草稿

在 Claude Code 輸入：

```text
/computer-software-risk-report 用 <snapshot-folder>/<alias>-inventory-<date>-v<N>.json 產生 v<N> 追蹤更新報告，比較上一版
```

在 Codex 改用 `$computer-software-risk-report` 開頭，其餘相同。

> 不比較上一版時，把「追蹤更新報告，比較上一版」改為「全新報告」；第一版一律為全新報告。

結果：`<folder>` 內出現報告草稿 `<alias>-inventory-<date>-v<N>.md` 與 `regenerate-sop.md`，追蹤更新報告的 ② 與 ③ 表格尾端有「上一版版本」與「修復狀態」欄，接著 agent 逐項列出線上查詢的連線主機、送出內容、寫入 `<cache-folder>` 的位置與預估大小，並詢問是否同意。

### 6. 回覆是否同意線上查詢

```text
同意
```

結果：`<snapshot-folder>` 內出現 `<alias>-inventory-<date>-v<N>-risk.json`，`<folder>` 內的報告更新為含漏洞、停止支援與新版資訊的同一版，報告 ⑤ 依資料夾列出專屬快取的檔案數、大小與來源主機或「本機產生」，狀態為「已刪除」。

> 回覆「不同意」時不連網、不執行 brew、不建立 `<cache-folder>`，報告 ④ 註明未執行線上查詢。

### 7. 確認 Homebrew 安裝清單與預設快取未改變

```bash
{ find <brew-prefix>/Cellar <brew-prefix>/Caskroom -maxdepth 3 -exec stat -f '%m %N' {} +; find <brew-cache> -exec stat -f '%m %z %N' {} +; } | sort | shasum
```

結果：與步驟 1 相同的雜湊值。

### 8. 確認專屬快取已刪除

```bash
ls <cache-folder>
```

結果：`ls: <cache-folder>: No such file or directory`。

## Windows

### 1. 收集快照

```powershell
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File <skill>/scripts/collect-windows.ps1 -OutputPath <snapshot-folder>\<alias>-inventory-<date>-v<N>.json -MachineAlias <alias>
```

結果：最後一行為 `Snapshot written: <項目數> items; sources ok <成功數> of <來源數>.`

> `Get-AuthenticodeSignature` 檢查簽章時可能連網查詢憑證撤銷狀態。

### 2. 確認快照為合法 JSON

```powershell
Get-Content -Raw -Encoding UTF8 <snapshot-folder>\<alias>-inventory-<date>-v<N>.json | ConvertFrom-Json | Out-Null; 'OK'
```

結果：`OK`。

### 3. 產生報告草稿

在 Claude Code 輸入：

```text
/computer-software-risk-report 用 <snapshot-folder>\<alias>-inventory-<date>-v<N>.json 產生 v<N> 追蹤更新報告，比較上一版
```

在 Codex 改用 `$computer-software-risk-report` 開頭，其餘相同。

> 不比較上一版時，把「追蹤更新報告，比較上一版」改為「全新報告」；第一版一律為全新報告。

結果：`<folder>` 內出現報告草稿 `<alias>-inventory-<date>-v<N>.md` 與 `regenerate-sop.md`，追蹤更新報告的 ② 與 ③ 表格尾端有「上一版版本」與「修復狀態」欄，接著 agent 逐項列出線上查詢的連線主機、送出內容、寫入位置與預估大小，包括 winget 自己的資料夾，並詢問是否同意。

### 4. 回覆是否同意線上查詢

```text
同意
```

結果：`<snapshot-folder>` 內出現 `<alias>-inventory-<date>-v<N>-risk.json`，`<folder>` 內的報告更新為同一版，報告 ⑤ 依資料夾列出專屬快取與 winget 資料夾內更新的檔案數與大小。

> 回覆「不同意」時不連網、不執行 winget、不建立 `<cache-folder>`，報告 ④ 註明未執行線上查詢。

### 5. 確認專屬快取已刪除

```powershell
Test-Path <cache-folder>
```

結果：`False`。
