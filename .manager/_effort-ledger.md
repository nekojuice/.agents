# Work Effort Ledger

One row per evaluated run, from its `eval-effort.md` after the orchestrator's review. Grades are low, medium, or high; record the orchestrator's grade when it differs from the eval grade.

| Run | Date | Task type | Volume | Agent load | User load | Main attribution | Orchestrator / eval model | Report |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30-tutorial-gui-console-feedback | 2026-11-30 | skill revision from feedback handoff（manager, non-product） | low | medium | high | 方法層加 agent 行為：需求對照以編號代替內容、使用者已定方向被列成待決；異動決策未逐字對回使用者原話 | Claude Opus 5.5 / Claude Opus 5.5 | `_runs/2026-11-30-tutorial-gui-console-feedback/eval-effort.md` |
| 2026-12-02-security-risk-analysis-skill | 2026-12-02 | new skill from two handoffs（manager, non-product） | low | high | medium（eval: high） | 任務難度為主（安全腳本與兩套流程合併的驗證量）；方法層假設：附安全腳本的新 skill 首批即派設計審查、需求對照把「好讀」拆成結構與行文；負擔紀錄缺章跨 run 重複 | Claude Opus 5.5 / Claude Opus 5.5 | `_runs/2026-12-02-security-risk-analysis-skill/eval-effort.md` |
| 2026-12-03-security-analysis-incident-feedback | 2026-12-03 | skill revision from usage-feedback handoff plus a new cross-skill normative skill（manager, non-product） | low | high | high | agent 行為為主：建議與落地超出交接和定案（跨 run 重複），提問未附所指內容；任務本身：中途追加跨 skill 規範、決策清單偏長 | Claude Opus 5.5 / Claude Opus 5.5 | `_runs/2026-12-03-security-analysis-incident-feedback/eval-effort.md` |
| 2026-12-08-security-analysis-report-feedback | 2026-12-08 | skill revision from usage-feedback handoffs plus a user-added design（manager, non-product） | medium | high | high | agent 行為為主：使用者的新設計做得比所說多、舉例當新題目（跨 run 第三次）；方法層：改 skill 前應先給異動彙總表；任務本身：html 檢查腳本繞過手法多；環境：額度中斷與 context 壓縮 | Claude Opus 5.5 / Claude Opus 5.5 | `_runs/2026-12-08-security-analysis-report-feedback/eval-effort.md` |
