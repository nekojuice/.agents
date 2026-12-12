# Project Status

Updated: 2026-12-12

## Current milestone

M7 進行中：下一版 skill 進化（run `2026-11-04-next-skill-evolution`）。新增 `orchestrator-helper` 1.0（SK-H），orchestrator-factory 1.13 加入討論與收斂（SK-DC），code-review 1.2 規格軸加入成品設計檢查（SK-CR）；2026-11-10 起 orchestrator-factory 1.14 與 change review 1.2 加入非實作計畫路線（SK-PR）；皆已修改、審查並沖入 manager，skill commit `82af4c8`、`e8232a9`，待試用。2026-11-11 起新增 `skill-feedback-notes` 1.0，orchestrator-factory 1.15、orchestrator-pm 1.7 引用（SK-FN），已修改、審查並沖入 manager，skill commit `f46066e`，待試用。2026-11-18 起新增 `work-effort-eval` 1.0，orchestrator-factory 1.16、orchestrator-pm 1.8 引用並新增跨 run 台帳（SK-EF，run `2026-11-18-skill-expression-and-effort`），已修改、審查並沖入 manager，skill commit `cf064a2`，待試用。2026-11-30 起依教學寫法回饋修改 doc-general-guide 1.3、doc-tutorial-guide 1.1、doc-user-guide 1.3，orchestrator-pm 1.9 需求對照可讀性（SK-TG，run `2026-11-30-tutorial-gui-console-feedback`），已修改、審查並沖入 manager，skill commit `06fa676`，待試用。2026-12-02 起依兩份交接新增 `security-analysis` 1.0（SK-SA，run `2026-12-02-security-risk-analysis-skill`），經四輪審查並沖入 manager，skill commit `a95d5d8`，待試用。2026-12-03 依首次實際使用回饋修訂為 1.1，並新增 `deliverables-guide` 1.0，orchestrator-factory 1.17、orchestrator-pm 1.10、orchestrator-helper 1.1、orchestrator-reverse-spec 1.2 引用（SK-SA、SK-DL，run `2026-12-03-security-analysis-incident-feedback`），已修改、審查並沖入 manager，skill commit `38fdb23`、`0e0aeca`，待試用。2026-12-08 依 skill 回饋盤點（run `2026-12-08-skill-feedback-triage`）分三批修改：出處與自決揭露（SK-PV，run `2026-12-08-provenance-and-self-decision`）、E2E 邊界（SK-EB，run `2026-12-08-e2e-boundaries`）、記錄與評估（SK-RE，run `2026-12-08-recording-and-eval`），涉及 orchestrator-factory 1.18、orchestrator-pm 1.11、discuss-first 1.4、change-review-request 1.3、e2e-review 1.4、opsx-propose-guide 1.8、opsx-apply-guide 1.6、skill-feedback-notes 1.2、work-effort-eval 1.1；經兩輪審查並沖入 manager，skill commit `ad88b87`，待試用。2026-12-09 更正非產品路線的使用者關卡（SK-RG，run `2026-12-09-user-review-gate`）：修改前由使用者看需求對照、git diff 改由修改後派的 review worker 審，另訂只在使用者問狀態時給的進度總覽，兩份文件 factory、helper 也可用；涉及 orchestrator-pm 1.12、orchestrator-factory 1.19、orchestrator-helper 1.2、pm-intake-triage 1.2、pm-status-review 1.5；經兩輪審查並沖入 manager，skill commit `80a2799`，待試用。2026-12-11 收錄新 skill `computer-software-risk-report` 1.0（SK-CSR，run `2026-12-11-installed-software-audit-intake`）：盤點 macOS 或 Windows 電腦上已安裝的軟體並產出風險報告；草稿由其他工作區交來並試用過，收錄時只做內容審查（無秘密與個資）、文字修訂與改名，審查通過，skill commit `2e25658`，未 push。2026-12-12 依 Windows 首次使用回饋修訂為 1.1（SK-CSR，run `2026-12-11-csrr-windows-feedback`）：一次檢查一個版本、檢查結束即定稿、同次的修改原地更新本版，另修 Windows 判斷規則與收集腳本；審查通過，未 commit，Windows 腳本改動未實機驗證。2026-12-11 起收錄新 skill `project-art-assets` 1.0（SK-PA，run `2026-12-11-project-art-assets-intake`）：交來的草案含來源專案題材，改寫為通用方法加各專案的 `.art/` 知識庫，可重用技法收在 skill 附屬文件；來源 session 依它替專案補建 `.art/`，兩輪回饋經差異比較修訂，三輪審查通過，未 commit。

M6 進行中：factory 插入 agent E2E review。2026-11-04 起第二輪實用回饋修正（run `2026-11-04-skill-feedback-round`）：e2e-review 1.3、orchestrator-factory 1.12、orchestrator-pm 1.6、pm-factory-handoff 1.5，並新增 `.factory/archive/` 收尾歸檔；已修改、審查（八輪）、沖入 manager 並 commit（`0210cc7`、`9ebb2e1`）。skill 已 commit（`aecd92e`、`6bccacb`），第一階段試用成功。e2e-review 1.2（API surface、測試資料、recipes）在 run `2026-11-04-e2e-review-surfaces-recipes` 修改並經兩輪審查修正，commit `981f2af`；factory 1.11 與 opsx guide 對齊 commit `d731431`。M4、M5 已完成並沖入 manager。

## Active cases

| ID | Type | Outcome or question | Stage | Confidence | Factory run | Next checkpoint |
| --- | --- | --- | --- | --- | --- | --- |
| SK-E | initiative | factory 插入 agent E2E review | verifying | medium | none | 持續試用，穩定後由使用者驗收 |
| SK-E2 | initiative | e2e-review 1.2 實用回饋修正（V1～V32、1.1 未解回饋、factory 收尾與跨 run 檔歸檔） | verifying | high | none | 已 commit；持續試用 |
| SK-H | initiative | 新增 orchestrator-helper 輔助指揮者 | verifying | medium | none | 已 commit（82af4c8）；試用 |
| SK-DC | initiative | factory 討論與收斂（orchestrator-factory 1.13） | verifying | medium | none | 已 commit（82af4c8）；試用 |
| SK-CR | initiative | code-review 規格軸加入成品設計檢查（code-review 1.2） | verifying | medium | none | 已 commit（82af4c8）；試用 |
| SK-PR | initiative | factory 非實作計畫路線（orchestrator-factory 1.14、change review 1.2） | verifying | medium | none | 已 commit（e8232a9）；試用 |
| SK-FN | initiative | skill 使用後改良的回饋迴圈（skill-feedback-notes 1.0、orchestrator-factory 1.15、orchestrator-pm 1.7） | verifying | medium | none | 已 commit（f46066e）；試用 |
| SK-EF | initiative | 工作時長與工作強度評估（work-effort-eval 1.0、orchestrator-factory 1.16、orchestrator-pm 1.8） | verifying | medium | none | 已 commit（cf064a2）；試用 |
| SK-TG | initiative | 文件 skill 教學寫法回饋（doc-general-guide 1.3、doc-tutorial-guide 1.1、doc-user-guide 1.3、orchestrator-pm 1.9） | verifying | medium | none | 已 commit（06fa676）；下次寫教學時試用 |
| SK-SA | initiative | 資安分析 skill（security-analysis 1.4，風險與事件兩種模式；1.1–1.3 依使用回饋修訂，1.2 加入精簡版與急件模式，1.3 風險報告改為單一報告與定稿格式，1.4 加入交付前事實核對；doc-general-guide 1.4 新增修改既有文件） | verifying | medium | none | 1.4 已 commit（db086ab）；下次資安分析時試用 |
| SK-DL | initiative | 交付資料夾規範（deliverables-guide 1.0，四個 orchestrator 引用） | verifying | medium | none | 已 commit（38fdb23）；下次產出交付物時試用 |
| SK-PV | initiative | 出處與自決揭露（orchestrator-factory 1.18、orchestrator-pm 1.11、discuss-first 1.4、change-review-request 1.3） | verifying | medium | none | 已 commit（ad88b87）；下次 factory 收斂與 manager 非產品路線時試用 |
| SK-EB | initiative | E2E 邊界（e2e-review 1.4、opsx-propose-guide 1.8、opsx-apply-guide 1.6、orchestrator-factory 1.18） | verifying | medium | none | 已 commit（ad88b87）；下次 agent E2E review 時試用 |
| SK-RE | initiative | 記錄與評估（skill-feedback-notes 1.2、work-effort-eval 1.1、兩個 orchestrator 的引用句） | verifying | medium | none | 已 commit（ad88b87）；下次 run 收尾評估時試用 |
| SK-RG | initiative | 修改前的使用者關卡改為需求對照、新增進度總覽（orchestrator-pm 1.12、orchestrator-factory 1.19、orchestrator-helper 1.2、pm-intake-triage 1.2、pm-status-review 1.5） | verifying | medium | none | 已 commit（80a2799）；下次非實作、有前後異動的任務時試用 |
| SK-TP | initiative | thought-palette-extract 1.2 跟進工具現況 | verifying | low | none | 已 commit（847ee2b）；後續修改由使用該 skill 的專案提出 |
| SK-CSR | initiative | 收錄新 skill computer-software-risk-report（1.0 收錄、1.1 依 Windows 回饋修訂） | verifying | medium | none | 1.0 已 commit（2e25658），1.1 未 commit；下次在 Windows 使用時驗證收集腳本 |
| SK-PA | initiative | 收錄新 skill project-art-assets 1.0（美術資產路線，專案知識放 `.art/`） | verifying | medium | none | 未 commit；來源專案已依它補建 `.art/`，待第二個專案使用 |
| SK-MI | debt | manager 收錄交接來的 skill 時，任務範圍、版本與收錄判斷出錯（2026-12-11 起三個 run 共更正 7 次） | inbox | medium | none | 使用者決定是否修訂 orchestrator-pm 與 create-skill-guide |
| SK-R2 | debt | 元素對照重拆時發現的殘留不一致 | inbox | medium | none | 下一輪修改 skill 時併入 |
| SK-X2 | initiative | 從歷次工作紀錄抽取通用規則 | inbox | medium | none | 使用者決定何時開蒐集輪 |

## Known gaps

- 歷次工作紀錄尚未蒐集（SK-X2）。
- 殘留不一致未修（SK-R2；正文在各元素對照 §3）。
- agent E2E review 只完成第一階段試用，長期穩定度待觀察。
- SK-E2 的 e2e-review 修改尚未在實際專案重跑驗證（冒煙測試在暫存專案）。
- SK-H、SK-DC、SK-CR、SK-PR、SK-FN、SK-EF、SK-TG、SK-DL、SK-PV、SK-EB、SK-RE、SK-RG、SK-TP 尚未試用；SK-CSR 的 macOS 流程在收錄前已於其他工作區試用一次，Windows 收集腳本從未在實機執行，1.1 的腳本改動也只做靜態檢查；SK-PA 只在來源專案補建 `.art/` 試用過，06a、07a 的技法都只在一個專案驗證過；SK-SA 1.0、1.1 各試用一次（事件模式），1.2 的風險模式用於一次報告改版、回饋已併入 1.3；1.3、1.4 尚未試用。
- `change-log` 使用者要檔案時寫到工作目錄，與 `deliverables-guide` 的位置不同；未處理。
- run `2026-12-02-security-risk-analysis-skill` 的 5 筆 skill 筆記：工作評估兩筆已在 SK-RE 處理；其餘三筆（安全相關腳本的審查配置、「好讀」拆成結構與行文、peer 回覆只存在紀錄檔）為觀察，再出現時再議。
- need-ask-user-guide 可靠度未驗證，檢討延後（SK-NA）。
- SK-EF 的錨點：work-effort-eval 1.1 已依多個 run 的校準觀察補上計數定義（SK-RE），門檻與閒置門檻未改，仍需經試用校正。

## Decisions needed

- 無。

## Recently accepted

- 2026-12-12 computer-software-risk-report 的版本規則：同一次檢查的修改直接改本版，使用者指定或隔一段時間重新執行才開新版；交付檔不是草稿；共用的 deliverables-guide 不改（run `2026-12-11-csrr-windows-feedback` `requirements-comparison.md` § 4）。
- 2026-12-12 project-art-assets 不保留來源專案題材，改為通用方法加各專案 `.art/` 知識庫；試用回饋 D1–D7、E1–E5 經差異比較定案（run `2026-12-11-project-art-assets-intake`）。
- 2026-12-11 新 skill 名稱定為 `computer-software-risk-report`；在本 repo 首次建立為 1.0，其他工作區的試用不算出版（run `2026-12-11-installed-software-audit-intake` `requirements-comparison.md` § 11）。
- 2026-12-09 章程定稿：使用者確認 run `2026-12-09-user-review-gate` 的待套用草稿，章程拿掉草案標記；「先決策、後修改」與權限段改為修改前看需求對照、修改後由 review worker 審 diff。
- 2026-11-04 第一階段 agent E2E 試用成功，commit `aecd92e`、`6bccacb`、`981f2af`、`d731431`：SK-E（持續試用）。
- 2026-11-02 非產品路線規範化，commit `f668f77`、`ce63c61`：SK-R。
- 2026-11-02 pm 與 factory 協調、自動化，commit `481d881`、`576d71a`：SK-C。
- 2026-10-20 第一輪 skill 改善，tag v1.1：SK-F、SK-P、SK-D、SK-D2。
