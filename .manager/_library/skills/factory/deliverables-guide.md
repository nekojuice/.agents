# deliverables-guide 元素對照

- 分支：factory
- 對照版本：`skills/deliverables-guide/SKILL.md` version 1.0，last_updated 2026-12-03T08:52:06
- 讀過的檔案：`skills/deliverables-guide/SKILL.md`、`skills/deliverables-guide/agents/openai.yaml`
- 狀態：已檢查，2026-12-03 移入 manager 正式文件

## 1. 摘要

`deliverables-guide` 規定 manager、factory、helper 的 run 在沒有指定輸出路徑時，交付產物放在哪裡、資料夾叫什麼、何時開新版本，以及哪些檔案可以放。交付產物指使用者能直接展示或寄給別人的檔案。

run 根目錄放 `deliverables/`，每次交付一個版本資料夾 `<YYYY-MM-DD>_<topic>_v<N>`，加一份索引 `README.md`。草稿就地更新；使用者確認定稿或指示送出後就不再修改，改動另開下一版。限閱資料只在領域需要時放在版本資料夾的 `restricted/`，不隨交付送出。領域 skill 決定檔案內容與交出時點，本 skill 決定位置、命名與版本。

## 2. 元素

| # | 群組 | 元素 | 內容 | 出處章節 |
| --- | --- | --- | --- | --- |
| E1 | 觸發條件 | 適用範圍 | manager、factory、helper 的 run 產出要給使用者或他人看的檔案，且沒有指定路徑；使用者或 helper 契約指定路徑時用該路徑 | frontmatter description；When it applies |
| E2 | 觸發條件 | 可自動啟用 | `disable-model-invocation: false`；`agents/openai.yaml` 為 `allow_implicit_invocation: true` | frontmatter；`agents/openai.yaml` |
| E3 | 邊界條件 | 不適用 | 沒有 manager、factory、helper run 的 session；就地修改的程式、規格、skill 與其他受管物件；worker 交回的產物；角色間交接檔與工作評估；run 狀態、筆記、staging、審查紀錄、腳本、中間資料、備份 | description；When it applies |
| E4 | 邊界條件 | 既有資料夾 | 本規範適用前交出的資料夾不改名不搬移；之後的新版一律依本規範 | When it applies |
| E5 | 產物格式 | 位置 | run 根目錄 `deliverables/`，名稱固定；helper 自有工作區用其根目錄，寄宿在 manager 或 factory run 時用宿主的 `deliverables/` 與索引，契約另訂除外；根目錄只放索引與版本資料夾 | Layout |
| E6 | 產物格式 | 版本資料夾命名 | `<YYYY-MM-DD>_<topic>_v<N>`：日期為資料夾建立日、之後不改名；主題英文 kebab-case、寫出內容、不用泛稱，同一交付物各版沿用；版本只用 `v1`、`v2`… | Layout |
| E7 | 產物格式 | 中文主題 | 使用者要求時主題可用中文，以 `-` 連接、不含空白與 Windows 禁用字元；`deliverables/`、日期、版本不變 | Layout |
| E8 | 產物格式 | 檔案 | 依內容命名、語言隨交付物；每份文件開頭寫日期與版本，單檔寄出也看得出版本 | Layout |
| E9 | 判斷規則 | 版本 | 草稿就地更新，含使用者審閱後的修改；使用者確認定稿或指示送出才算交出；領域 skill 可自訂交出單位（例如輪次），每個單位一個版本；交出後不改，任何改動另開下一版，領域 skill 可把更正留到下一次交付；交出的版本保留，未交出的草稿可刪並刪除索引列；多份交付物各自編號 | Versions |
| E10 | 產物格式 | 索引 | `deliverables/README.md`：Folder、Topic、Version、Status（`draft`、`handed-over`）、Handed over、Recipients（知道時才填）、Restricted、Changes from previous version；建立與交出時更新；索引不屬於任何交付物 | Index |
| E11 | 邊界條件 | 可放內容 | 只放可直接展示或寄出的檔案與其使用的圖片或附件；交付物不依賴資料夾外的檔案，不連到 run 工作檔 | What goes in |
| E12 | 邊界條件 | 限閱 | `restricted/` 只在領域需要時放在版本資料夾內，不隨交付送出、不進版控，run 在受版控 repo 內時先確認 ignore 規則；內容由領域 skill 決定 | What goes in |
| E13 | 判斷規則 | 與領域 skill 分工 | 領域 skill 決定檔案、寫法與交出時點；本規範決定位置、資料夾名稱、何時開新版，這三點以本規範為準，使用者另說除外；worker 只在被指派草稿版本資料夾內的確切路徑時寫入 | Relation to other skills |
| E14 | 流程步驟 | 交出 | 給使用者版本資料夾路徑並列出送出的檔案；有 `restricted/` 時同一句說明它留下、不隨同送出 | Handing over |

## 3. 其他

- **只用日期、不到時間**：使用者要求名稱帶時間戳記；採日期加版本號，時間到秒會讓名稱難讀。審查時已記錄（來源 run `reviews/_triage.md` D13）。
- **以 `_` 分隔日期、主題、版本**：刻意不同於 run 資料夾的 `-`，讓主題可含連字號。
- **`change-log` 預設寫到工作目錄**：使用者要檔案時寫 `CHANGELOG-<date>.md` 到工作目錄，與本規範的位置不同；使用者未要求修改，未處理。
- **沒有專屬 README**：根目錄 `README.md` 的 skill 一覽已列入（協作與判斷）。

## 4. 與前版差異

新 skill，無前版。
