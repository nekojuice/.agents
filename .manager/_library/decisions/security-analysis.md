# 資安分析為單一 skill、兩種模式

- Status: accepted
- Scope: security-analysis
- Date: 2026-12-02；updated 2026-12-03
- Authority: 使用者明確指示（2026-12-02，manager run `2026-12-02-security-risk-analysis-skill`）：兩份 skill 交接合併成一個獨立 skill，內部區分模式；2026-12-03 依首次實際使用回饋修訂（manager run `2026-12-03-security-analysis-incident-feedback` Round 1–5）

## Decision

程式與掃描報告的風險分析、事件期間的 log 解析，做成一個 skill `security-analysis`，分 `risk` 與 `incident` 兩種模式。兩種模式共用唯讀派工、機密與個資處理、判定加信心分數、主持者抽查與報告呈現規則；各自的流程與方法放在各模式的參考檔。

## How to apply

- 建議在 manager run 內執行，不強制；factory、helper 或單一 session 也可使用。
- 可自動啟用，但有啟用閘：先告知使用者啟用與模式、只做寫計畫所需的唯讀盤點、提出派工計畫（量少時說明由主持者自己看），使用者以語意授權後才開始分析。
- 主要記載工作流程；報告採固定格式：修復狀態用 emoji，與判定分開；每項一節、自給自足，不另出 CSV；先一頁結論。
- 報告行文以讀者不讀程式碼、不點連結也看得懂為準；每次交付前派一位只拿交付檔的易讀性 reviewer。
- 腳本只收跨專案有意義的三支（安全解壓、遮罩機密、報告核對）；依專案或掃描工具而異的處理寫成方法。
- 配置分成安全必要與預設：限閱與一般內容分開、證據與工作區和限閱區不進版控也不進交付、金鑰不交出、工作資料夾在目標 repo 外為安全必要；其餘名稱、格式、判定詞、worker 類型與 brief 形式可依宿主慣例。
- 工作資料夾可在專案的 manager、factory run 或專案外；在專案外先檢查是否在 git repo 內，是則暫停請使用者確認。
- worker 之間用 HMAC 標記；交付物用依序編號的簡單別名，讓讀者容易辨識。
- 機密明文預設禁止寫入任何地方；只有極端事件需要、且使用者明確同意時才可寫入限閱區，並記錄同意。
- 在既有 run 中途啟用不寫規則，由使用的 agent 自行判斷。
- 交付資料夾依 `deliverables-guide`；事件模式一輪一個版本。
- 規則為主、腳本為輔：檢查腳本由負責的 session 當場編寫或調整。
- skill 本文與 manager 正式文件不含來源專案資訊；來源材料只留在 run。
