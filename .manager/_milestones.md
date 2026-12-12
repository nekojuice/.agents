# Milestones and Progress Ledger

Updated: 2026-12-12

> Durable progress ledger. Status glyphs project the canonical work-item stages (see state-model), not a second vocabulary. Change a status only on evidence, during status reconciliation.
> ✅ done　🟡 in progress　⬜ not started　⚠️ transitional (usable stand-in, proper solution pending)

## Milestone ledger

| # | Milestone | Axis | Status | Evidence | Human acceptance |
| --- | --- | --- | --- | --- | --- |
| M1 | skill 改善第一輪：拆解、對應訴求、異動決策 | 分析 | ✅ | run 2026-10-19-skill-improvement | 2026-10-20 |
| M2 | 第一輪沖入 skill 本文 | 實作 | ✅ | tag v1.1；兩輪審查報告在 run 內 | 2026-10-20 |
| M3 | 歷次紀錄規則蒐集與下一輪改善 | 分析 | ⬜ | — | 未 |
| M4 | pm 與 factory 協調、自動化 | 實作 | ✅ | commit 481d881、576d71a；run 2026-11-02-pm-factory-coordination | 2026-11-02（使用者指示沖入後 commit） |
| M5 | 非產品路線工作流程規範化 | 實作 | ✅ | commit f668f77、ce63c61；run 2026-11-02-non-product-route-workflow | 2026-11-02（使用者指示沖入後 commit） |
| M6 | factory 插入 agent E2E review | 實作 | 🟡 | commit aecd92e、6bccacb、981f2af、d731431；run 2026-11-03-agent-e2e-review、2026-11-04-e2e-review-surfaces-recipes、2026-11-04-skill-feedback-round；commit 0210cc7、9ebb2e1 | 第一階段試用成功（2026-11-04），整體未驗收 |
| M7 | 下一版 skill 進化：orchestrator-helper、factory 討論與收斂、成品設計檢查、非實作計畫路線、skill 回饋迴圈、工作評估、教學寫法回饋、資安分析、交付資料夾規範、出處與自決揭露、E2E 邊界、記錄與評估、修改前的使用者關卡、電腦軟體風險報告、美術資產路線 | 實作 | 🟡 | commit 82af4c8、e8232a9、f46066e、cf064a2、06fa676、a95d5d8、38fdb23、0e0aeca、e5af7ee、e35bd20、0e177ec、ad88b87、80a2799；run 2026-11-04-next-skill-evolution、2026-11-18-skill-expression-and-effort、2026-11-30-tutorial-gui-console-feedback、2026-12-02-security-risk-analysis-skill、2026-12-03-security-analysis-incident-feedback、2026-12-08-security-analysis-report-feedback、2026-12-08-provenance-and-self-decision、2026-12-08-e2e-boundaries、2026-12-08-recording-and-eval、2026-12-09-user-review-gate、2026-12-11-installed-software-audit-intake、2026-12-11-csrr-windows-feedback、2026-12-11-project-art-assets-intake | 未 |

## Feature progress

| Capability | 拆解 | 異動決策 | 沖入 | Overall | Note |
| --- | --- | --- | --- | --- | --- |
| factory 分支 | ✅ | ✅ | ✅ | ✅ | |
| pm 分支 | ✅ | ✅ | ✅ | ✅ | |
| 文件分支 | ✅ | ✅ | ✅ | ✅ | 新增 doc-tutorial-guide、doc-openapi-guide |
| pm 與 factory 協調、自動化 | ✅ | ✅ | ✅ | ✅ | 委派預設 peer；自動化兩段流程 |
| 非產品路線流程 | ✅ | ✅ | ✅ | ✅ | references/non-product-route.md |
| agent E2E review | ✅ | ✅ | 🟡 | 🟡 | 1.2 加入 API surface 與 recipes；1.3 實用回饋修正與 factory 收尾歸檔已沖入並 commit |
| orchestrator-helper | ✅ | ✅ | ✅ | 🟡 | 1.0 已建立並沖入，待試用 |
| factory 討論與收斂 | ✅ | ✅ | ✅ | 🟡 | orchestrator-factory 1.13 已沖入，待試用 |
| 成品設計檢查 | ✅ | ✅ | ✅ | 🟡 | code-review 1.2 已沖入，待試用 |
| 非實作計畫路線 | ✅ | ✅ | ✅ | 🟡 | orchestrator-factory 1.14、change review 1.2 已沖入，待試用 |
| skill 回饋迴圈 | ✅ | ✅ | ✅ | 🟡 | skill-feedback-notes 1.0 已建立並沖入，待試用 |
| 工作時長與工作強度評估 | ✅ | ✅ | ✅ | 🟡 | work-effort-eval 1.0 已 commit 並沖入，待試用 |
| 教學寫法回饋 | ✅ | ✅ | ✅ | 🟡 | doc-general-guide 1.3、doc-tutorial-guide 1.1、doc-user-guide 1.3、orchestrator-pm 1.9 已 commit 並沖入，待試用 |
| 資安分析 | ✅ | ✅ | ✅ | 🟡 | security-analysis 1.0、1.1 各試用一次；1.2–1.4 依回饋修訂，已 commit（e5af7ee、e35bd20、dda6fdd、db086ab）並沖入，待試用 |
| 交付資料夾規範 | ✅ | ✅ | ✅ | 🟡 | deliverables-guide 1.0 與四個 orchestrator 引用已 commit（38fdb23）並沖入，待試用 |
| 出處與自決揭露 | ✅ | ✅ | ✅ | 🟡 | orchestrator-factory 1.18、orchestrator-pm 1.11、discuss-first 1.4、change-review-request 1.3 已 commit（ad88b87）並沖入，待試用 |
| E2E 邊界 | ✅ | ✅ | ✅ | 🟡 | e2e-review 1.4、opsx-propose-guide 1.8、opsx-apply-guide 1.6 已 commit（ad88b87）並沖入，待試用 |
| 記錄與評估 | ✅ | ✅ | ✅ | 🟡 | skill-feedback-notes 1.2、work-effort-eval 1.1 已 commit（ad88b87）並沖入，待試用 |
| 修改前的使用者關卡 | ✅ | ✅ | ✅ | 🟡 | 需求對照為修改前的關卡，另訂進度總覽；orchestrator-pm 1.12、orchestrator-factory 1.19、orchestrator-helper 1.2、pm-intake-triage 1.2、pm-status-review 1.5 已 commit（80a2799）並沖入，待試用 |
| 電腦軟體風險報告 | ✅ | ✅ | ✅ | 🟡 | 1.0 已 commit（2e25658）；1.1 依 Windows 回饋修訂並審查通過，未 commit；Windows 收集腳本未實測 |
| 美術資產路線 | ✅ | ✅ | ✅ | 🟡 | project-art-assets 1.0 已建立並經三輪審查，未 commit；來源專案已補建 `.art/` |

## In progress

| Work item | Axis | Target | Stage | Evidence |
| --- | --- | --- | --- | --- |
| SK-E | 實作 | M6 | verifying | commit aecd92e、6bccacb、981f2af、d731431 |
| SK-E2 | 實作 | M6 | verifying | run 2026-11-04-skill-feedback-round；commit 0210cc7、9ebb2e1 |
| SK-H | 實作 | M7 | verifying | run 2026-11-04-next-skill-evolution；`orchestrator-helper-draft.md` |
| SK-DC | 實作 | M7 | verifying | run 2026-11-04-next-skill-evolution；`requirements-comparison-factory-closing-questions.md`、`reviews/_triage.md` |
| SK-CR | 實作 | M7 | verifying | run 2026-11-04-next-skill-evolution；code-review 1.2 |
| SK-PR | 實作 | M7 | verifying | run 2026-11-04-next-skill-evolution；`changes/_index.md`、`reviews/_triage-plan-route.md` |
| SK-EF | 實作 | M7 | verifying | run 2026-11-18-skill-expression-and-effort；`changes/_index-effort.md`、`reviews/_triage-effort.md` |
| SK-FN | 實作 | M7 | verifying | run 2026-11-04-next-skill-evolution；`changes/_index-skill-feedback-loop.md`、`reviews/_triage-skill-feedback-loop.md` |
| SK-TG | 實作 | M7 | verifying | run 2026-11-30-tutorial-gui-console-feedback；`changes/_index.md`、`reviews/_triage.md` |
| SK-SA | 實作 | M7 | verifying | run 2026-12-02-security-risk-analysis-skill、2026-12-03-security-analysis-incident-feedback、2026-12-08-security-analysis-report-feedback、2026-12-10-security-analysis-notes-intake、2026-12-10-security-analysis-factcheck；`changes/_index.md`、`reviews/_triage.md` |
| SK-DL | 實作 | M7 | verifying | run 2026-12-03-security-analysis-incident-feedback；`changes/01`–`03`、`reviews/_triage.md` 第一輪 |
| SK-PV | 實作 | M7 | verifying | run 2026-12-08-provenance-and-self-decision；`requirements-comparison.md`、`reviews/_triage.md`、`reviews/recheck-fix-round.md` |
| SK-EB | 實作 | M7 | verifying | run 2026-12-08-e2e-boundaries；`requirements-comparison.md`、`reviews/_triage.md` |
| SK-RE | 實作 | M7 | verifying | run 2026-12-08-recording-and-eval；`requirements-comparison.md`、`reviews/_triage.md` |
| SK-RG | 實作 | M7 | verifying | run 2026-12-09-user-review-gate；`requirements-comparison.md`、`reviews/_triage.md` |
| SK-TP | 實作 | M7 | verifying | run 2026-12-09-thought-palette-extract-1-2；`requirements-comparison.md`、`reviews/_triage.md` |
| SK-CSR | 實作 | M7 | verifying | run 2026-12-11-installed-software-audit-intake；`requirements-comparison.md` § 11、`reviews/review-01.md`、`reviews/_triage.md`；run 2026-12-11-csrr-windows-feedback；`changes/01-csrr-1.1.md`、`reviews/_triage.md` |
| SK-PA | 實作 | M7 | verifying | run 2026-12-11-project-art-assets-intake；`changes/01`–`04`、`diff-comparison-v1-review.md`、`diff-comparison-v1-alignment.md`、`reviews/_triage*.md` |

## Backlog / not started

| Item | Type | Related case | Evidence |
| --- | --- | --- | --- |
| SK-X2 | initiative | M3 | — |
| SK-R2 | debt | — | 各元素對照 §3 |
