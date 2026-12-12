# PM Backlog

> 只記錄專案中立的抽象訴求；來源證據在對應 run 內。

## Inbox

| ID | Type | Summary | Source | Stage | Next action |
| --- | --- | --- | --- | --- | --- |
| SK-X2 | initiative | 從歷次工作紀錄抽取通用規則，收納為 skill 元素 | 2026-10-19 交接 | inbox | 另開蒐集輪；SK-FN 的回饋筆記可作為原料來源 |
| SK-E | initiative | factory 插入 agent E2E review：新增 e2e-review、review queue 與 issue backlog 拆分、人工清單精簡 | 2026-11-03 使用者 | verifying | 已 commit（aecd92e、6bccacb、981f2af、d731431）；第一階段試用成功，持續試用 |
| SK-E2 | initiative | e2e-review 實用回饋修正：試跑、報告、更正（amend）、預演、測試資料與帳號通用規則、驅動與秘密；factory 每輪收尾、不得自行升級需人工項、跨 run 檔收尾歸檔到 `.factory/archive/`、manager 撿走長期條目 | 2026-11-04 使用者 | verifying | 已 commit（0210cc7、9ebb2e1）；持續試用 |
| SK-H | initiative | 新增 `orchestrator-helper`：獨立的輔助指揮者，契約依工作當下由發動者指定，持有自己的簡單脈絡，授權下 manager 與 factory 可指揮 | 2026-11-04 使用者 | verifying | 已 commit（82af4c8）並沖入；試用 |
| SK-DC | initiative | factory 討論與收斂：討論不當成動工計畫、自主記筆記與 manager 交接、提問前查紀錄；行動前收斂，決策每題必附推薦，零題也停下 | 2026-11-05 使用者 | verifying | 已 commit（82af4c8）並沖入；試用 |
| SK-CR | initiative | code-review 規格軸加入成品設計檢查：apply 後依已定目標判斷做成的設計，與 apply 前的 change 文件審查分工 | 2026-11-05 使用者 | verifying | 已 commit（82af4c8）並沖入；試用 |
| SK-DSE | initiative | 新增 `design-system-extraction` 擴充 skill（抽取 → 重建 → 框架遷移，Tailwind 為通用表達語言）；併入 research、discuss-first、create-skill-guide、skill-feedback-notes、need-ask-user-guide 的回饋 | 2026-11-17 使用者 | verifying | 已 commit（18a1670）並沖入；試用 |
| SK-FN | initiative | skill 使用後改良的回饋迴圈：新增 skill-feedback-notes，factory、manager 引用；收尾交接給 skill repo 的 manager | 2026-11-11 使用者 | verifying | 已 commit（f46066e）並沖入；試用 |
| SK-EF | initiative | 工作時長與工作強度評估：新增 work-effort-eval，orch 工作中記錄、收尾派 eval 評估與歸因；factory、manager 自動啟用；manager 新增跨 run 台帳 | 2026-11-18 使用者 | verifying | 已 commit（cf064a2）並沖入（f3ecc2a）；試用 |
| SK-TG | initiative | 文件 skill 的教學寫法回饋：補充改為句尾引用、段末集中且只收有價值訊息的註解；重複操作用共用步驟加自給自足卡片；只寫讀者要做的事（無暫時設定、無完成狀態）；依實際新版畫面；父層新增共用的「一步一動作」定義與「名稱與說明不含會調整的值」；需求對照寫成不必打開來源也看得懂 | 2026-11-30 skill 回饋交接與使用者 | verifying | 已 commit（06fa676）並沖入；試用 |
| SK-SA | initiative | 新增 `security-analysis`：程式與掃描報告的風險分析、事件期間的 log 解析兩種模式，共用唯讀派工、機密與個資處理、固定報告格式與行文規則、交付前易讀性審查；三支通用腳本；1.1 依首次實際使用回饋：配置分安全必要與預設、限閱實務規則、交付物用別名、資料庫 log 判讀、跨來源題；1.2 依 1.1 使用回饋：交付分詳細版與精簡版（md 或 html，讀者問題、部分遮碼）、事件模式的急件模式、IP 與行為分析方法、`line_at.py` 與報告檢查腳本的一般檢查；1.3 依風險模式報告改版回饋：單一報告（正式機與開發版並列）、使用者核可的定稿格式（四段結論、新總表與明細、用詞表放最後）、等級不問使用者、相依套件與前端函式庫查公開弱點資料庫（經啟動關卡授權）、可讀性審閱加結論逐行與名稱不一致、報告檢查腳本改依新格式；通用改版方法與中英文半形空格放進 doc-general-guide 1.4；1.4 依交付前事實核對回饋：風險報告實質修改後先分批對程式逐項核對、複讀範圍與等級爭議收斂、高* 的兩個條件、圖例補條款、等級編號與納入由主持者決定、相依套件依站台分項 | 2026-12-02 skill 交接與使用者；2026-12-03、2026-12-08、2026-12-10 使用回饋交接與使用者 | verifying | 1.0 已 commit（a95d5d8）；1.1 已 commit（0e0aeca）；1.2 已 commit（e5af7ee、e35bd20、0e177ec）；1.3 已 commit（dda6fdd）；1.4 已 commit（db086ab）並沖入；下次資安分析時試用 |
| SK-DL | initiative | 新增 `deliverables-guide`：未指定路徑的交付產物放 run 下 `deliverables/` 的版本資料夾、交出後不改、索引與可放內容；四個 orchestrator 引用 | 2026-12-03 使用者 | verifying | 已 commit（38fdb23）並沖入；試用 |
| SK-PR | initiative | factory 非實作工作的選用計畫路線：計畫 → 計畫審查（沿用 change review，可多輪）→ 執行；產物審查需使用者授權 | 2026-11-10 使用者 | verifying | 已 commit（e8232a9）並沖入；試用 |
| SK-PV | initiative | 出處與自決揭露：factory 收斂寫成 run 檔，有使用者依據與沒有依據各一張表、每列標來源，沒有依據的分「告知、預設採用」與「需決定」；接手時查早期設計的依據；change 審查固定查沒揭露的無依據設計；使用者決定以 run 檔與 manager 文件為正本；忠實記錄使用者的話、先查再說、採納建議前查證、平行審查全部交回才寫檔、修正輪做前後對照；discuss-first 評估使用者提案先確認目的、不擴大範圍；manager 非產品路線每列標出處、篩掉能自行決定的題、使用者的設計只給最小機制、修改後逐列自查（修改前給使用者看的文件已由 SK-RG 更正為需求對照） | 2026-12-07、2026-12-08 skill 回饋交接、skill 筆記與使用者 | verifying | 已 commit（ad88b87）並沖入；試用 |
| SK-EB | initiative | E2E 邊界：付費端點只限專案規範或使用者事先列出的，其餘列人工驗收；啟動會自動處理工作、寫入資料或呼叫外部服務的程序前先確認前提；畫面項只靠 API、資料庫或文件判斷算限制；會改正式環境的腳本放專案內隨程式交付，請使用者執行前先說明用途；使用者指定值時不自行保留其他預設；E2E 觀察與已定案決定衝突時進待決 | 2026-12-08 skill 回饋交接與使用者 | verifying | 已 commit（ad88b87）並沖入；試用 |
| SK-RE | initiative | 記錄與評估：使用者更正 agent 行為時也記 skill 筆記（限 factory、manager、helper 的 run），每筆當下寫入；工作評估的打點加開始修改、起草文件、中斷與恢復，起草時間算 agent 時間；決策清單、審查輪次、流程提醒、使用者開啟的修正輪補上計數定義，新增流程變更與審查發現數 | 2026-12-08 skill 回饋交接與 skill 筆記 | verifying | 已 commit（ad88b87）並沖入；試用 |
| SK-RG | initiative | 修改前的使用者關卡改為需求對照：非產品路線修改前由使用者看定案的需求對照（語意層面的 diff 預覽，檔名 `requirements-comparison.md`、標題固定「<主題>：需求與對照」）並指示後才改，git diff 改由修改後派的 review worker 審；新增進度總覽（`progress-summary.md`、標題固定「<主題>：進度總覽」），是管理層報告，只在使用者問狀態時給，不是判斷依據也不是關卡；依問內容或問狀態辨識兩份文件；factory、helper 在非實作、會改動既有對象的任務也用這兩份文件；拿掉 `changes/_summary.md` | 2026-12-09 使用者 | verifying | 已 commit（80a2799）並沖入；試用 |
| SK-TP | initiative | thought-palette-extract 1.2 跟進工具現況：關聯說明改為工具已畫出、不能編輯、刪除元素連帶清除、融合只補缺少的配對；第 2 步以文字提問；盤總分說明與程式一致；相容約束只新增選填欄位；1.1 審查剩餘的措辭修正。工具尚未完成的部分（關聯修改走草稿區、MCP 直接交付）留待使用該 skill 的專案提出 | 2026-12-09 使用者 | verifying | 已 commit（847ee2b）並沖入；試用 |
| SK-R2 | debt | 元素對照重拆時發現的殘留不一致：orchestrator-pm、pm-factory-handoff、pm-status-review、orchestrator-factory、commit-message-suggestion、peer-agent-coordination 與兩份 readme（正文在各對照 §3） | 2026-11-02 元素對照 | inbox | 下一輪修改 skill 時併入 |
| SK-CSR | initiative | 收錄新 skill `computer-software-risk-report`：盤點 macOS 或 Windows 電腦上已安裝的軟體，離線收集快照、經同意查詢漏洞與停止支援、產出可追蹤版本的風險報告；只能明確呼叫；收錄前做內容審查、文字修訂與改名 | 2026-12-11 交接與使用者 | verifying | 1.0 已 commit（2e25658）；1.1 依 Windows 首次使用回饋修訂（run 2026-12-11-csrr-windows-feedback），未 commit；Windows 收集腳本待實機驗證 |
| SK-PA | initiative | 收錄新 skill `project-art-assets`：美術資產路線（規劃、靜態、分層與零件、動畫設計、場景與角色方法、驗證、交付、資產管理、產圖夥伴）；skill 只放方法與可重用技法，各專案的規格、技法、否決做法與渲染程式放專案的 `.art/` 知識庫；只能明確呼叫 | 2026-12-11 交接與使用者 | verifying | 未 commit；待第二個專案使用，驗證 `.art/` 初始化與 Validated in 累加；元素對照 §3 的 9 項殘留不一致（門檻尺度、驗證腳本與 08 章說法等）待下一輪修訂 |
| SK-MI | debt | manager 收錄交接來的已完成 skill：任務範圍以交接的「要做的事」與使用者指示為準（回饋上標的 skill 不構成修改要求）；收錄已完成 skill 時先做內容審查，不當成需求對照與重新設計；在本 repo 首次建立即為 1.0；交出需求對照時待決問題寫在訊息本文 | 2026-12-11 使用者更正（run skill-notes 1–5）；2026-12-11–12 另兩個 run 再更正 2 次：收錄判斷不只是文字審查（要判斷收錄、駁回或改方案），交接點名的共用 skill 不是修改範圍 | inbox | 使用者決定是否開 run 修訂 orchestrator-pm、create-skill-guide |

## Deferred

| ID | Summary | Reason | Revisit condition |
| --- | --- | --- | --- |
| SK-NA | 檢討 need-ask-user-guide：篇幅是否過多；能否抑制亂問又不讓 agent 自己決策錯誤；提問要附上所指內容、不只寫使用者沒讀過的文件編號 | 可靠度未驗證，使用者目前只在 agent 明顯亂問時手動使用（2026-11-30） | 使用者決定檢討此 skill 時；或 agent 再次出現只寫編號、不附內容的提問 |
| SK-AF | 美術資產 run 交接中對共用 skill 的 7 項回饋（orchestrator-factory、change review、skill-feedback-notes、peer-agent-coordination、work-effort-eval、need-ask-user-guide） | 使用者指示只記錄：當時用的是舊版 skill，側寫可能已不可考 | 之後的任務對同一個 skill 有相同回饋，且對照現行版本確認仍存在；正文在 run `2026-12-11-project-art-assets-intake` `deferred-feedback.md` |

## Rejected or answered

| ID | Summary | Outcome | Evidence or response |
| --- | --- | --- | --- |
| SK-F | factory 分支：人工驗證清單抽象化、審查三分類與補脈絡、orchestrator 判斷力、待決事項呈現、修訂輪、代為 commit、歸檔條件、worker 續用、狀態檔防重複、討論模式邊界、propose 驗證骨架安全、範例匿名、跨 repo 契約、factory run 移入 `_runs/` | 已完成，使用者驗收 | tag v1.1；決策見 library |
| SK-P | pm 分支：非產品路線、工廠參照 manager 的邊界、交接回流、worker 多產物與拆解模式 | 已完成，使用者驗收 | tag v1.1；決策見 library |
| SK-D | 文件分支：新增 doc-tutorial-guide、子 skill 繼承架構、類型路由、通用規則補強 | 已完成，使用者驗收 | tag v1.1；決策 doc-skill-family |
| SK-D2 | 新增 doc-openapi-guide 並列入父層類型路由 | 已完成，使用者驗收 | tag v1.1 |
| SK-X1 | 建置發布結果一致性的檢查項 | 不做 | 建置與發布高敏感、各專案差異大、agent 看不到部署目標 |
| SK-X5 | java-coding-style 屬專案專用且含外部專案名稱 | 已處理 | 自使用者級移除，改由專案工作區託管 |
| SK-C | pm 與 factory 協調、自動化：factory 主動交接、檢查清單兩級、manager 委派用 peer、待沖入區、自動化兩段流程 | 已完成，使用者確認沖入 | run `2026-11-02-pm-factory-coordination`；決策 automation-authorization、manager-project-level |
| SK-R | 非產品路線的工作流程規範化：需求對照、審查輪、元素對照同步、staging 位置；併修上一輪殘留不一致 | 已完成，使用者確認沖入 | run `2026-11-02-non-product-route-workflow`；orchestrator-pm `references/non-product-route.md` |
