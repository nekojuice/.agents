# security-analysis 元素對照

- 分支：other
- 對照版本：`skills/security-analysis/SKILL.md` version 1.0，last_updated 2026-12-02T18:44:51
- 讀過的檔案：`skills/security-analysis/SKILL.md`、`agents/openai.yaml`、`references/` 全部（`risk-analysis.md`、`incident-analysis.md`、`report.md`）、`assets/` 全部（`worker-brief.md`、`dispatch-plan.md`、`risk-report.template.md`、`incident-report.template.md`）、`scripts/` 全部（`safe_unzip.py`、`mask_secrets.py`、`report_check.py`）
- 狀態：已檢查，2026-12-02 移入 manager 正式文件

## 1. 摘要

`security-analysis` 是唯讀的資安分析 skill：一位主持者準備材料、派唯讀 worker、回原始證據抽查，再寫交付物。兩種模式共用核心規則：

- `risk`：原始碼加 SAST／SCA 掃描報告。判斷每筆掃描項目是否成立、找掃描漏掉的問題、重新評等級、追蹤開發與正式環境的修復狀態，交付主報告（必要時加正式環境版與架構專欄）。
- `incident`：事件期間的 log 與選用的主機證據。回答攻擊者做了什麼、哪些成功、拿走什麼、還要調閱什麼，每輪交付一個資料夾。

流程：告知啟用與模式 → 閘前唯讀盤點 → 提出派工計畫 → 使用者授權 → 產生雜湊金鑰、派 worker → 抽查 → 綜整（風險模式可加複核輪；事件模式去重起草）→ 寫交付物 → 核對腳本、易讀性 reviewer、交付前逐檔檢查 → 交付。

## 2. 元素

| # | 群組 | 元素 | 內容 | 出處章節 |
| --- | --- | --- | --- | --- |
| E1 | 觸發條件 | 適用範圍 | 使用者要做資安風險分析、分診或比較掃描報告、交來事件 log 要分析；不用於一般 code review、正式主機上的即時事件應變、修正程式、程式與 log 以外的稽核 | frontmatter description |
| E2 | 觸發條件 | 可自動啟用 | `disable-model-invocation: false`；`agents/openai.yaml` 為 `allow_implicit_invocation: true` | frontmatter；`agents/openai.yaml` |
| E3 | 判斷規則 | 選模式 | 依材料與使用者的問題選；兩種解讀都成立時才問 | 開頭 |
| E4 | 流程步驟 | 宿主 | 建議在 manager run 執行，不強制；factory、helper、單一 session 皆可；沒有 run 時自建工作資料夾 | Hosting |
| E5 | 流程步驟 | 與 manager 銜接 | worker 以 `pm-investigation-worker` 派出；本 skill 的 brief 是其格式與限制；findings、CSV、草稿路徑都列為指定產物；判定即狀態；信心用 0–100；「run 的筆記」指宿主狀態檔，無宿主時為 `work/notes.md` | Hosting |
| E6 | 產物格式 | 四個區域 | `inputs/`、`findings/`、`work/`（含 `work/restricted/`）、`deliverables/`（含 `restricted/`）；工作資料夾在目標 repo 外且不入版控 | Hosting |
| E7 | 人閘 | 啟用閘 | 告知啟用與模式；閘前只做寫計畫所需的唯讀盤點（列檔、頂層結構、各規則筆數、讀部署段、讀 log 首末行取時區與期間、算雜湊、解壓）；提出派工計畫；使用者以自己的話授權後才開始分析，派 worker 或主持者自看皆同 | Activation gate |
| E8 | 判斷規則 | 授權涵蓋範圍 | 計畫寫明的複核輪上限、事件去重 worker、涵蓋不足時重做、交付前易讀性審查都在授權內；新範圍或計畫外 worker 才回頭問 | Activation gate |
| E9 | 邊界條件 | 唯讀與隔離 | 不改程式、設定、工作樹；以 `git show <ref>:<path>` 讀他版；不在正式主機執行任何東西；不執行或載入證據、不連證據中的位址；只用宣告的證據；使用者陳述的環境事實當前提；寫入被拒即停 | Read-only and isolation |
| E10 | 邊界條件 | 機密 | 機密值不出現在任何檔案、報告、回覆；只寫位置、鍵名與存在明文；不以機密值搜尋；設定檔經 `mask_secrets.py` 讀取；文件即使不在範圍也掃機密 | Sensitive data |
| E11 | 邊界條件 | 個資 | 真實個資只放 `restricted/`；其他地方寫「見 file:line」或帶金鑰雜湊前綴（HMAC-SHA256 前 8 碼）；金鑰授權後、派工前產生，放 `work/restricted/` 不交出；對照表只在 `restricted/`；標記前先正規化；攻擊者自填的測試值可照寫 | Sensitive data |
| E12 | 流程步驟 | 派工 | 每位 worker（易讀性 reviewer 除外）拿填好佔位符的 worker brief；指示只寫範圍、問題、輸出路徑與要讀的參考章節；計畫寫明誰等誰；宿主不能派工時主持者依計畫順序自己做 | Dispatch |
| E13 | 判斷規則 | 判定與信心 | 每個結論有判定與 0–100 信心並附理由；信心是對所下判定的把握，證明充分的誤判或無證據也可高分；工具命中、單一時間、可疑名稱只是線索；Needs confirmation 必寫缺什麼與誰能確認；五段信心表各模式有證據對照 | Verdict and confidence |
| E14 | 驗證 | 主持者抽查 | 每份 findings 抽 3–5 個關鍵結論回原始證據；必查：風險模式的高與 `High*`、掃描評高但判誤報者；事件模式的成功寫入、敏感端點成功、外洩推論、急件通知引用的事實；去重草稿中判定或信心上升者與急件立即動作再查一次；查 worker 產出不含機密與個資 | Orchestrator spot-check |
| E15 | 人閘 | 交付 | 已交付者不改；風險報告在使用者說定稿或已轉出才算交付；事件每輪結束算交付；交付記檔名與日期；點名要給的檔案、打包排除 `restricted/`、限閱只給使用者指定的收件人；交付前逐檔檢查無機密、個資、金鑰、限閱檔；人工核對摘要筆數 | Deliverables |
| E16 | 驗證 | 易讀性 reviewer | 風險報告在第一份草稿給使用者前與每次實質改寫後、事件在每輪結束前；不拿 worker brief，只拿短指示與逐檔清單；寫 `work/readability-<n>.md`：讀不懂的句子、未解釋的識別字或代號、每項自己理解的嚴重度與後果；主持者比對後改寫，改到等級或後果者再讀一次；主持者不代做 | Deliverables |
| E17 | 流程步驟 | 與使用者對話 | 評等級前釐清「外部、公開」指的範圍；問單一報告只答該報告；是非題先一句與最多三點 | Talking with the user |
| E18 | 流程步驟 | 風險準備 | 範圍、先畫拓樸、壓縮檔安全解壓、PDF 轉文字並優先 CSV、推定掃描對應的 commit、單次掃描內部編號並保留掃描工具自己的識別、欄位對照表 | `risk-analysis.md` §1 |
| E19 | 流程步驟 | 風險派工軸 | 模組軸、主題軸（三位）、掃描分診（每規則一批，相依另一批）、選用架構軸；人數隨程式規模，量大先合併並說明 | `risk-analysis.md` §2 |
| E20 | 判斷規則 | 風險判定與等級 | Confirmed、Partly confirmed、False positive、Fixed（只用於掃描分診）、Needs confirmation；報告項目只用前兩者與 Needs confirmation；判定依缺陷仍在或最後存在的版本；worker 建議等級、主持者定案；拓樸未知維持 `High*`；未使用不等於退役；說不在 repo 前先查歷史 | `risk-analysis.md` §3 |
| E21 | 驗證 | 綜整與複核 | 每筆掃描項目都要有判定；合併成 `R-NN`；只把兩軸不一致、單一來源的高、原始碼可解的待確認送複核，複核回傳前提、判定、信心、證據 | `risk-analysis.md` §4 |
| E22 | 流程步驟 | 多版本 | 兩次掃描比對（唯一配對才沿用判定，歧義派工，路徑相依的設定、授權、相依變了也重審）；正式環境過濾（各環境版本是使用者陳述的前提，未知則 ❓）；增量合併四張表；相依分診以實際解析版本為準、找不到呼叫不等於不可達 | `risk-analysis.md` §5 |
| E23 | 判斷規則 | 修復狀態決定表 | 開發版與正式版狀態對應 ✅🛠️🟡❌⏸️❓ 與放哪份報告；狀態與判定分開 | `risk-analysis.md` §6 |
| E24 | 產物格式 | 架構專欄 | 使用者要求才寫；現況、設計問題、目標架構三部分（長期、可接受短期、底線）、路線圖、待決；資料儲存是一級元件；術語首次出現附定義 | `risk-analysis.md` §7 |
| E25 | 流程步驟 | 事件準備 | 證據清單（含雜湊）、環境前提、問題清單（每題一個主要來源） | `incident-analysis.md` §1 |
| E26 | 流程步驟 | 事件派工 | 前端、後端、交叉比對（有主機證據才設）、去重起草；請求 CSV 放 `work/restricted/`；去重在其他 worker 完成並抽查後開始 | `incident-analysis.md` §2 |
| E27 | 判斷規則 | 事件判定與證據層級 | Proven、Proven (request)、Inferred、No evidence、Needs confirmation；回應碼只證明回應；寫入或外洩只在證據到達的層級判 Proven；不以時間單獨辨識攻擊請求 | `incident-analysis.md` §2 |
| E28 | 流程步驟 | 解析方法 | W3C 格式、UA 指紋、前端轉送對後端（一對多候選信心上限 69）、錯誤 log 對照、寫入行為、首見識別值外洩推論、各 UA 取得內容、防護元件只記錄模式、來源位址、程式證據、主機證據 | `incident-analysis.md` §3 |
| E29 | 判斷規則 | 受害等級 | L1 已被操作到 L5 只被偵察 | `incident-analysis.md` §4 |
| E30 | 流程步驟 | 資料調閱 | 寫要什麼、向誰、回答哪題，依負責團隊分組；外洩清單由資料擁有者以稽核紀錄、當時快照或經審查的唯讀查詢回答，不重送攻擊者輸入並註明時間點 | `incident-analysis.md` §5 |
| E31 | 產物格式 | 報告共用規則 | 先一頁結論；一個狀態圖例；窄總表（ID、狀態、名稱、等級、類別、判定與信心、優先序）；每項一節自給自足；項目只在一個檔；無過程細節、無修訂標記；筆數取自總表；每檔先寫範圍；無機密與個資 | `report.md` §1 |
| E32 | 產物格式 | 項目欄位 | 等級、判定、信心、情境、證據、建議處置、處置類型、優先序、正式環境、位置、來源、掃描項目、參考、使用者回饋；標題為「狀態 emoji、ID、等級 — 名稱」 | `report.md` §1.2 |
| E33 | 產物格式 | 行文 | 白話先於識別字；參考連結每項最多一個；證據先文字後 `file:line`；一句一個主要事實、條件放句首；術語不進名稱與情境、在項目內首次出現時解釋；代號在交付物內說明；單一語言 | `report.md` §1.3 |
| E34 | 產物格式 | 等級定義 | 以後果與誰能造成定義高、`High*`、中、低、資訊；等級是修正前的評估 | `report.md` §1.4 |
| E35 | 產物格式 | 風險交付物 | 主報告八節（含與上次交付的差異）；正式環境版沿用第 1–5、7 節；ID 首次交付後不重編；摘要先寫各等級未修筆數與 P0 筆數 | `report.md` §2；`risk-report.template.md` |
| E36 | 產物格式 | 事件交付物 | 每輪一個資料夾：README（含判定、信心、受害等級、優先序說明與差異）、急件通知、結論、受害、時間線、完整 IOC 清單、待確認與調閱、`restricted/` | `report.md` §3；`incident-report.template.md` |
| E37 | 驗證 | 腳本 | `safe_unzip.py` 拒絕越界、絕對路徑、符號連結、同路徑成員、超量，先解到暫存再改名；`mask_secrets.py` 依鍵名與值樣式遮罩、判斷不了編碼就拒絕；`report_check.py` 核對總表、明細、總覽與圖例的一致性並對過程細節、修訂標記、像程式碼的名稱給警告 | `scripts/` |
| E38 | 流程步驟 | 工具注意 | 腳本寫成檔案以 `python -I` 執行、放暫存區；終端亂碼改寫檔；heredoc 會改反斜線序列；大檔串流；改報告前先備份並斷言錨點唯一 | Known tool pitfalls |

## 3. 其他

- 本版無已知不一致；四輪審查（洩漏、一般、兩份設計、行文）的處置在來源 run 的 `reviews/_triage.md`。
- 摘要句中的筆數由人工核對，核對腳本不解析自由文字。

## 4. 與前版差異

新 skill，無前版。
