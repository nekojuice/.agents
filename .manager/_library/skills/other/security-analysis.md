# security-analysis 元素對照

- 分支：other
- 對照版本：`skills/security-analysis/SKILL.md` version 1.1，last_updated 2026-12-03T10:19:45
- 讀過的檔案：`skills/security-analysis/SKILL.md`、`agents/openai.yaml`、`references/` 全部（`risk-analysis.md`、`incident-analysis.md`、`report.md`）、`assets/` 全部（`worker-brief.md`、`dispatch-plan.md`、`risk-report.template.md`、`incident-report.template.md`）、`scripts/` 全部（`safe_unzip.py`、`mask_secrets.py`、`report_check.py`）
- 狀態：已檢查，2026-12-03 依 1.1 更新

## 1. 摘要

`security-analysis` 是唯讀的資安分析 skill：一位主持者準備材料、派唯讀 worker、回原始證據抽查，再寫交付物。兩種模式共用核心規則：

- `risk`：原始碼加 SAST／SCA 掃描報告。判斷每筆掃描項目是否成立、找掃描漏掉的問題、重新評等級、追蹤開發與正式環境的修復狀態，交付主報告（必要時加正式環境版與架構專欄）。
- `incident`：事件期間的 log 與選用的主機證據。回答攻擊者做了什麼、哪些成功、拿走什麼、還要調閱什麼，每輪交付一個版本資料夾。

流程：告知啟用與模式 → 閘前唯讀盤點 → 提出派工計畫 → 使用者授權 → 產生雜湊金鑰、派 worker → 抽查 → 綜整（風險模式可加複核輪；事件模式去重起草）→ 寫交付物 → 核對腳本、易讀性 reviewer、交付前逐檔檢查 → 交付。

## 2. 元素

| # | 群組 | 元素 | 內容 | 出處章節 |
| --- | --- | --- | --- | --- |
| E1 | 觸發條件 | 適用範圍 | 使用者要做資安風險分析、分診或比較掃描報告、交來事件 log 要分析；不用於一般 code review、正式主機上的即時事件應變、修正程式、程式與 log 以外的稽核 | frontmatter description |
| E2 | 觸發條件 | 可自動啟用 | `disable-model-invocation: false`；`agents/openai.yaml` 為 `allow_implicit_invocation: true` | frontmatter；`agents/openai.yaml` |
| E3 | 判斷規則 | 選模式 | 依材料與使用者的問題選；兩種解讀都成立時才問 | 開頭 |
| E4 | 流程步驟 | 宿主 | 建議在 manager run 執行，不強制；factory、helper、單一 session 皆可；沒有 run 時自建工作資料夾，位置見 E6 | Hosting |
| E5 | 流程步驟 | 與 manager 銜接 | worker 預設以 `pm-investigation-worker` 派出；本 skill 的 brief 預設是其格式與限制；findings、CSV、草稿路徑都列為指定產物；判定即狀態；信心用 0–100；「run 的筆記」指宿主狀態檔，無宿主時為 `work/notes.md` | Hosting |
| E6 | 邊界條件 | 安全必要 | 不因宿主慣例改變：限閱資料與其他內容分開；證據、工作區、限閱區不進版控；證據與工作區不複製進交付，限閱資料不進送出的檔案、只在版本資料夾的 `restricted/`；金鑰不交出；工作資料夾在目標 repo 外，可在專案的 manager、factory run 或專案外（桌面、下載、暫存）；在專案外先以 `git rev-parse` 檢查是否在 git repo 內（含上層），是則暫停請使用者確認 | Hosting § Required for safety |
| E39 | 產物格式 | 預設配置 | `inputs/`、`findings/`、`work/`（請求 CSV、別名對照、金鑰在 `work/restricted/`）、`deliverables/`（依 `deliverables-guide` 一次交付一個版本資料夾，沒有宿主 run 時放工作資料夾下）；交付資料夾依 `deliverables-guide`，其他名稱、計畫格式、判定詞、worker 類型與 brief 形式是預設，可依宿主慣例；改名的限閱區仍是限閱區；brief 與宿主共通規則合併時保留 Required for safety、Sensitive data 與 brief 的唯讀、機密段 | Hosting § Default layout |
| E7 | 人閘 | 啟用閘 | 告知啟用與模式；閘前只做寫計畫所需的唯讀盤點（列檔、頂層結構、各規則筆數、讀部署段、讀 log 首末行取時區與期間、算雜湊、解壓）；提出派工計畫；使用者以自己的話授權後才開始分析，派 worker 或主持者自看皆同 | Activation gate |
| E8 | 判斷規則 | 授權涵蓋範圍 | 計畫寫明的複核輪上限、事件去重 worker、涵蓋不足時重做、交付前易讀性審查都在授權內；新範圍或計畫外 worker 才回頭問 | Activation gate |
| E9 | 邊界條件 | 唯讀與隔離 | 不改程式、設定、工作樹；以 `git show <ref>:<path>` 讀他版；不在正式主機執行任何東西；不執行或載入證據、不連證據中的位址；只用宣告的證據；使用者陳述的環境事實當前提；寫入被拒即停 | Read-only and isolation |
| E10 | 邊界條件 | 機密 | 一條一件事、由採取動作的人遵守；機密值不出現在任何檔案、報告、回覆，只寫位置、鍵名與存在明文；明文例外：極端事件確實需要且使用者明確同意後才可寫入限閱區，同意、範圍、日期記入 run 筆記；不以機密值搜尋；設定檔經 `mask_secrets.py` 讀取；印原始碼時濾掉字串常數（換成長度）或用當場寫的腳本遮罩；可能印出個資時先過濾欄位或只輸出計數；只出現在工具輸出、未寫出者由 worker 回報、主持者記入筆記，寫進限閱區以外的檔案或回覆才算外洩並告知使用者；文件即使不在範圍也掃機密 | Sensitive data |
| E11 | 邊界條件 | 個資與標記 | 真實個資只放限閱區與派工指定路徑的請求 CSV；其他地方寫「見 file:line」或標記；worker 之間用金鑰雜湊前綴（HMAC-SHA256 前 8 碼），標記前先正規化；金鑰授權後、派工前產生，放工作區（預設 `work/restricted/`）不交出；交付物用依序編號的簡單別名（例如「案件 01」），主持者在工作區保留一份 run 的別名對照、跨輪沿用，各次交付的 `restricted/` 放用到的列；攻擊者自填的測試值可照寫 | Sensitive data |
| E40 | 邊界條件 | 限閱實務 | 回覆不列機密與真實個資、只給路徑；限閱檔不經推送工具送到其他裝置（例如手機）；收件對象記在限閱 README、run 筆記與交付索引；原始證據與 `inputs/` 視同限閱資料，不複製進交付、不推送 | Sensitive data |
| E12 | 流程步驟 | 派工 | 每位 worker（易讀性 reviewer 除外）拿填好佔位符的 worker brief（可與宿主共通規則合併）；指示只寫範圍、問題、輸出路徑與要讀的參考章節；計畫寫明誰等誰；宿主不能派工時主持者依計畫順序自己做 | Dispatch |
| E13 | 判斷規則 | 判定與信心 | 每個結論有判定與 0–100 信心並附理由；信心是對所下判定的把握，證明充分的誤判或無證據也可高分；工具命中、單一時間、可疑名稱只是線索；Needs confirmation 必寫缺什麼與誰能確認；五段信心表各模式有證據對照 | Verdict and confidence |
| E14 | 驗證 | 主持者抽查 | 每份 findings 抽 3–5 個關鍵結論回原始證據；必查：風險模式的高與 `High*`、掃描評高但判誤報者；事件模式的成功寫入、敏感端點成功、外洩推論、急件通知引用的事實；去重草稿中判定或信心上升者與急件立即動作再查一次；查 worker 產出不含機密與個資 | Orchestrator spot-check |
| E15 | 人閘 | 交付 | 每次交付是 `deliverables-guide` 的一個版本資料夾，使用者指定路徑除外；已交付者不改；風險報告在使用者說定稿或已轉出才算交付；事件每輪結束算交付；交付記檔名與日期；點名要給的檔案、打包排除 `restricted/`、限閱只給使用者指定的收件人；交付前逐檔檢查無機密、個資、金鑰、限閱檔；人工核對摘要筆數 | Deliverables |
| E16 | 驗證 | 易讀性 reviewer | 風險報告在第一份草稿給使用者前與每次實質改寫後、事件在每輪結束前；不拿 worker brief，只拿短指示與逐檔清單；寫 `work/readability-<n>.md`：讀不懂的句子、未解釋的識別字或代號、每項自己理解的嚴重度與後果；主持者比對後改寫，改到等級或後果者再讀一次；主持者不代做 | Deliverables |
| E17 | 流程步驟 | 與使用者對話 | 評等級前釐清「外部、公開」指的範圍；問單一報告只答該報告；是非題先一句與最多三點 | Talking with the user |
| E18 | 流程步驟 | 風險準備 | 範圍、先畫拓樸、壓縮檔安全解壓、PDF 轉文字並優先 CSV、推定掃描對應的 commit、單次掃描內部編號並保留掃描工具自己的識別、欄位對照表 | `risk-analysis.md` §1 |
| E19 | 流程步驟 | 風險派工軸 | 模組軸、主題軸（三位）、掃描分診（每規則一批，相依另一批）、選用架構軸；人數隨程式規模，量大先合併並說明 | `risk-analysis.md` §2 |
| E20 | 判斷規則 | 風險判定與等級 | Confirmed、Partly confirmed、False positive、Fixed（只用於掃描分診）、Needs confirmation；報告項目只用前兩者與 Needs confirmation；判定依缺陷仍在或最後存在的版本；worker 建議等級、主持者定案；拓樸未知維持 `High*`；未使用不等於退役；說不在 repo 前先查歷史 | `risk-analysis.md` §3 |
| E21 | 驗證 | 綜整與複核 | 每筆掃描項目都要有判定；合併成 `R-NN`；只把兩軸不一致、單一來源的高、原始碼可解的待確認送複核，複核回傳前提、判定、信心、證據 | `risk-analysis.md` §4 |
| E22 | 流程步驟 | 多版本 | 兩次掃描比對（唯一配對才沿用判定，歧義派工，路徑相依的設定、授權、相依變了也重審）；正式環境過濾（各環境版本是使用者陳述的前提，未知則 ❓）；增量合併四張表；相依分診以實際解析版本為準、找不到呼叫不等於不可達 | `risk-analysis.md` §5 |
| E23 | 判斷規則 | 修復狀態決定表 | 開發版與正式版狀態對應 ✅🛠️🟡❌⏸️❓ 與放哪份報告；狀態與判定分開 | `risk-analysis.md` §6 |
| E24 | 產物格式 | 架構專欄 | 使用者要求才寫；現況、設計問題、目標架構三部分（長期、可接受短期、底線）、路線圖、待決；資料儲存是一級元件；術語首次出現附定義 | `risk-analysis.md` §7 |
| E25 | 流程步驟 | 事件準備 | 證據清單（含雜湊；檔案多時依來源彙總，逐檔雜湊另存 manifest）；環境前提（含授權掃描或測試排程、正常作業時段）；問題清單每題一個主要來源，需多個來源的時段或事件題標為跨來源題，各來源 worker 各寫一節、由去重 worker 與主持者整合 | `incident-analysis.md` §1 |
| E26 | 流程步驟 | 事件派工 | 前端、後端、資料庫 log、交叉比對（有主機證據才設）、去重起草；請求 CSV 放派工指定的工作區路徑，不進 findings 與交付；資料庫 log CSV 含請求與回應摘要、是否截斷；去重在其他 worker 完成並抽查後開始，整合跨來源題、起草 README 的前輪背景，交回前自查各檔同一事件的判定、信心、數字一致 | `incident-analysis.md` §2 |
| E27 | 判斷規則 | 事件判定與證據層級 | Proven、Proven (request)、Inferred、No evidence、Needs confirmation；Inferred 不高於 89；No evidence 的信心表示對「現有 log 確實無法判斷」的把握；回應碼只證明回應；寫入或外洩只在證據到達的層級判 Proven；不以時間單獨辨識攻擊請求 | `incident-analysis.md` §2 |
| E28 | 流程步驟 | 解析方法 | W3C 格式、UA 指紋、前端轉送對後端（一對多候選信心上限 69）、錯誤 log 對照、寫入行為、首見識別值外洩推論（僅限 log 不含回應內容時）、各 UA 取得內容、防護元件只記錄模式、來源位址、程式證據、主機證據；含回應內容的資料庫 log 直接判讀並先判斷長欄位是否截斷、區分匯出截斷與程式上限；回應值是否為機密先比對正常流量，worker 標待確認，主持者抽查時讀部署版程式 | `incident-analysis.md` §3 |
| E29 | 判斷規則 | 受害等級 | L1 已被操作到 L5 只被偵察 | `incident-analysis.md` §4 |
| E30 | 流程步驟 | 資料調閱 | 寫要什麼、向誰、回答哪題，依負責團隊分組；資料庫 log 表匯出時確認長欄位不被截斷並記錄筆數；外洩清單由資料擁有者以稽核紀錄、當時快照或經審查的唯讀查詢回答，不重送攻擊者輸入並註明時間點 | `incident-analysis.md` §5 |
| E31 | 產物格式 | 報告共用規則 | 先一頁結論；一個狀態圖例；窄總表（ID、狀態、名稱、等級、類別、判定與信心、優先序）；每項一節自給自足；項目只在一個檔；無過程細節、無修訂標記；筆數取自總表；每檔開頭寫日期與版本、之後第一句寫範圍；無機密與個資，真實識別值用別名；`file:line` 是定位不是連結 | `report.md` §1 |
| E32 | 產物格式 | 項目欄位 | 等級、判定、信心、情境、證據、建議處置、處置類型、優先序、正式環境、位置、來源、掃描項目、參考、使用者回饋；標題為「狀態 emoji、ID、等級 — 名稱」 | `report.md` §1.2 |
| E33 | 產物格式 | 行文 | 白話先於識別字；參考連結每項最多一個；證據先文字後 `file:line`；一句一個主要事實、條件放句首；術語不進名稱與情境、在項目內首次出現時解釋；代號在交付物內說明；單一語言 | `report.md` §1.3 |
| E34 | 產物格式 | 等級定義 | 以後果與誰能造成定義高、`High*`、中、低、資訊；等級是修正前的評估 | `report.md` §1.4 |
| E35 | 產物格式 | 風險交付物 | 主報告八節（含與上次交付的差異）；正式環境版沿用第 1–5、7 節；ID 首次交付後不重編；摘要先寫各等級未修筆數與 P0 筆數 | `report.md` §2；`risk-report.template.md` |
| E36 | 產物格式 | 事件交付物 | 每輪一個版本資料夾：README（含判定、信心、受害等級、優先序說明、第二輪起 3–5 句前輪背景與差異）、急件通知、結論、受害、時間線、完整 IOC 清單、待確認與調閱、`restricted/`（別名對照、收件對象；明文例外時才有明文） | `report.md` §3；`incident-report.template.md` |
| E37 | 驗證 | 腳本 | `safe_unzip.py` 拒絕越界、絕對路徑、符號連結、同路徑成員、超量，先解到暫存再改名；`mask_secrets.py` 依鍵名與值樣式遮罩、判斷不了編碼就拒絕；`report_check.py` 核對總表、明細、總覽與圖例的一致性並對過程細節、修訂標記、像程式碼的名稱給警告 | `scripts/` |
| E38 | 流程步驟 | 工具注意 | 腳本寫成檔案以 `python -I` 執行、放暫存區（brief 也寫明）；終端亂碼改寫檔；heredoc 會改反斜線序列；大檔串流；印出的每行截斷長度；行號以位元組讀取、只以 LF 切行；改報告前先備份並斷言錨點唯一 | Known tool pitfalls |

## 3. 其他

- 本版無已知不一致；1.0 四輪審查的處置在 run `2026-12-02-security-risk-analysis-skill` 的 `reviews/_triage.md`，1.1 審查的處置在 run `2026-12-03-security-analysis-incident-feedback` 的 `reviews/_triage.md` 第二輪。
- **中途啟用沒有規則**：在既有 run 中途啟用、啟用前已做的統計、跨輪標記方式改變，使用者定案由使用的 agent 自行判斷，屬刻意設計。
- **沒有判定詞的中文對照**：使用者定案不加；報告行文規則要求固定標籤在報告語言中用一組一致的詞。
- **不擴充遮罩腳本**：原始碼字串常數與中文姓名以規則處理，檢查腳本由負責的 session 當場編寫或調整。
- 摘要句中的筆數由人工核對，核對腳本不解析自由文字。

## 4. 與前版差異

- 1.1（2026-12-03）：首次實際使用回饋與交付資料夾規範（來源：manager run 2026-12-03-security-analysis-incident-feedback `requirements-comparison.md` Round 1–5、`changes/04`；審查分類 `reviews/_triage.md` 第二輪）。新增：E39 預設配置、E40 限閱實務。修改：E4、E5、E6（四個區域改為安全必要）、E10、E11、E12、E15、E25、E26、E27、E28、E30、E31、E36、E38。
- 1.0（2026-12-02）：新 skill。
