# PM Library Index

## Facts

| Title | Status | Scope | Summary | Path |
| --- | --- | --- | --- | --- |

## Decisions

| Title | Status | Scope | Summary | Path |
| --- | --- | --- | --- | --- |
| manager 可修改 skill | accepted | 本 repo | skill 修改不屬程式實作；依 Non-product route reference：需求對照、異動決策、修改、審查、diff 驗收、擬稿 | decisions/manager-edits-skills.md |
| 專案中立規則 | accepted | 全 repo | skill 本文與 manager 正式文件不得含外部專案內容；外部材料只存 `_runs/` | decisions/project-neutrality.md |
| 資訊來源優先序 | accepted | 工廠與審查類 | 使用者 > manager 與主規格 > run 筆記 > change；工廠可唯讀 .manager | decisions/information-source-priority.md |
| 跨對象交接檔命名 | accepted | 工廠與 PM | handoff-<recipient>-<topic>.md，manager 與 factory 之間一律放 factory run；收件方不改檔 | decisions/handoff-file-naming.md |
| 代為 commit 的授權範圍 | accepted | commit 相關 | 明確要求或核可的自動化計畫才 commit；worker 不 commit；不含 push；新增 skill 用 feat | decisions/commit-on-request.md |
| 自動化授權契約 | accepted | PM 與工廠 | manager run 管批次施工；設計段開完 change，使用者一次檢視後依序施工；只預先授權逐 run 派工確認（含 Check 與 agent E2E）與每 run commit | decisions/automation-authorization.md |
| agent E2E review 階段 | accepted | 工廠與 E2E | Check 後、人工前由專責 E2E worker 實際操作；覆核後精簡人工清單；orchestrator 不自行升級需人工項；每輪收尾 | decisions/agent-e2e-review.md |
| 跨 run 檔收尾歸檔 | accepted | 工廠與 PM | 收尾時 queue 與 backlog 的已完成項目移入 `.factory/archive/<日期>-<類別>.md`；未完成留 factory；長期未處理由 manager 撿走 | decisions/factory-cross-run-archive.md |
| factory 討論與收斂 | accepted | 工廠 | 自由唯讀討論 → 行動前收斂與可選決策提問 → 行動流程；討論自主記筆記、可寫 manager 交接；收斂每題必附推薦，零題也停下，除非已授權 | decisions/factory-discuss-converge.md |
| factory 非實作計畫路線 | accepted | 工廠與審查 | 非實作工作要派工時推薦寫計畫 → 計畫審查 → 執行；審查沿用 change review、自動多輪；產物審查需使用者授權 | decisions/factory-plan-route.md |
| 工作時長與工作強度評估 | accepted | 工廠與 PM | 可選評估 skill，在本框架 orch 自動啟用；orch 工作中記錄、收尾派 eval 評估整段工作流程並歸因；三軸分開、次數加分級；跨 run 台帳在 manager；不做事前估計 | decisions/work-effort-eval.md |
| skill 使用後改良的回饋迴圈 | accepted | 工廠與 PM | 涉及改 skill 或追蹤 skill 品質時記回饋筆記，收尾交給 skill repo 的 manager 走非產品路線；驗證只在持有新舊兩版脈絡比較時 | decisions/skill-feedback-loop.md |
| orchestrator-helper 定位 | accepted | 輔助指揮者 | 獨立的彈性幫手；契約依工作當下由發動者指定；持有自己的簡單脈絡；授權下 manager 與 factory 可指揮 | decisions/orchestrator-helper.md |
| manager 停在專案層級 | accepted | PM 系列 | 只管方向、範圍、排程與狀態；factory 自查 .manager 不提問；正式檔先擬稿 | decisions/manager-project-level.md |
| 待決事項呈現 | accepted | 委派工作回報 | 只列阻擋且未記錄的決策；已記錄仍阻擋者列阻擋項；factory 只在收斂階段提問且必附推薦 | decisions/pending-decisions-presentation.md |
| 討論模式例外提醒 | accepted | 討論模式 | 只答所問；四類嚴重風險可一行提醒 | decisions/discussion-exception-reminders.md |
| 審查分類標記 | accepted | 審查類 | 三個共用分類與判定界線；apply 前審 change 設計，apply 後審成品設計 | decisions/review-finding-tags.md |
| 文件 skill 繼承架構與類型路由 | accepted | 文件 skill | 父層路由，子 skill 繼承並以覆寫表宣告衝突；一步一動作與通用名稱由父層定義；父層抑制「為什麼」，只有教學以註解有限度放寬 | decisions/doc-skill-family.md |
| 規則正本歸屬 | accepted | 全部 skill | 一條規則一個正本，其他引用 | decisions/rule-ownership.md |
| skill 檔頭的 extends 位置 | accepted | 全部 skill | extends 放 frontmatter 最外層 | decisions/skill-frontmatter-extends.md |
| 設計提取為擴充 skill | accepted | 設計提取 | 由 factory 計劃路線載入、依指令選段；不另做 orchestrator | decisions/design-system-extraction-extension.md |
| Tailwind 為通用樣式表達語言 | accepted | 設計提取與品牌 skill | 樣式一律 Tailwind 語法，含非 CSS 媒介；token 為數值唯一來源 | decisions/tailwind-style-notation.md |
| 資安分析為單一 skill、兩種模式 | accepted | 資安分析 | 風險分析與事件 log 解析合成一個 skill；建議 manager 執行不強制；自動啟用加啟用閘；固定報告格式與行文規則，交付前易讀性審查；只收三支通用腳本；配置分安全必要與預設、可依宿主慣例；交付物用簡單別名；機密明文例外需使用者同意；中途啟用由 agent 判斷；詳細版與精簡版、事件模式的急件模式、worker 不做網路操作 | decisions/security-analysis.md |
| 交付資料夾規範 | accepted | manager、factory、helper 的 run | 未指定路徑的交付產物放 run 下 `deliverables/`，每次交付一個 `<日期>_<主題>_v<N>` 版本資料夾，交出後不改；只放可展示或寄出的檔案；獨立 skill `deliverables-guide` 為正本，四個 orchestrator 引用 | decisions/deliverables-folder.md |

## Skill element maps

各 skill 目前的元素對照，依分支存放於 `skills/<branch>/<skill>.md`，見 `skills/index.md`。
