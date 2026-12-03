# 交付資料夾規範

- Status: accepted
- Scope: manager、factory、helper 的 run 交付產物
- Date: 2026-12-03
- Authority: 使用者明確指示（2026-12-03，manager run `2026-12-03-security-analysis-incident-feedback` Round 2）：任何交付產物在使用者沒指定路徑時，預設放在 run 下的專屬資料夾；做成獨立的規範型 skill，所有 orchestrator 知道並自動套用；名稱預設英文 kebab-case，使用者要求時交付層內可用中文

## Decision

新增自動啟用的 `deliverables-guide`，作為交付資料夾規則的唯一正本；`orchestrator-factory`、`orchestrator-pm`、`orchestrator-helper`、`orchestrator-reverse-spec` 各以一行引用。

## How to apply

- 只放可直接展示或寄出的檔案；worker 交回的產物、角色間交接檔、工作評估、run 狀態與工作檔都不放。
- run 根目錄 `deliverables/`，每次交付一個版本資料夾 `<YYYY-MM-DD>_<topic>_v<N>`：日期為建立日、不改名；主題寫出內容；使用者要求時主題可用中文。
- 使用者確認定稿或指示送出才算交出；交出後不改，改動另開新版本；領域 skill 可自訂交出單位（例如事件的一輪）。
- `deliverables/README.md` 索引：狀態、交出日、收件對象、是否含限閱、與前一版差異。
- 限閱資料只在領域需要時放在版本資料夾的 `restricted/`，不進版控、不隨交付送出；交出時列出送出的檔案。
- 位置、資料夾名稱、何時開新版以本規範為準；領域 skill 決定檔案內容與交出時點。
- 使用者或 helper 契約指定路徑時用該路徑；既有資料夾不改名不搬移。
