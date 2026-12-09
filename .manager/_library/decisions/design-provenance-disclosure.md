# 無依據設計的出處揭露

- Status: accepted
- Scope: orchestrator-factory、discuss-first、change-review-request、orchestrator-pm
- Date: 2026-12-08，2026-12-09 更正修正輪的使用者關卡
- Authority: 使用者明確指示（manager run `2026-12-08-provenance-and-self-decision` 的 `requirements-comparison.md` 與 Reply round 1；分類方向出自 run `2026-12-07-factory-feedback-intake` 的 `skill-change-summary-decision-recording.md`，使用者已核可；2026-12-09 更正出自 manager run `2026-12-09-user-review-gate` 的 `requirements-comparison.md` § 2）

## Decision

agent 自行帶入、沒有使用者依據的設計要看得出出處，不能在後續被當成定案。該 agent 自己決定的照做並告知，只有需要使用者的才問；分類依 `need-ask-user-guide`。接手或沿用既有設計時也要挑出來讓使用者知道。

## How to apply

- 已定區：agent 的提議在使用者接受前不進已定區（discuss-first）。
- factory 收斂：寫成 `_converge-NN.md`，有使用者依據與沒有依據各一張表，每列寫來源（細節見 `factory-discuss-converge.md`）。第二張表每列標「告知、預設採用」或「需決定」，分別對應 `need-ask-user-guide` 的 Reminders 與 Decisions needed；其中 agent 自行決定的項目屬資訊來源第 3 級。
- 接手或沿用：行動所依的早期設計（前一輪收斂、已歸檔的 change、沿用的腳本等，以來源情境為準）逐項查使用者依據，沒有的放第二張表；放在收斂第 1 步，因為每個行動都會經過這一步。
- change 文件審查：checklist 一律含一列「有沒有找不到依據又沒揭露的設計」；有而沒揭露判 gap，補揭露或拿掉即可修；已揭露的 agent 假設判 pass，再由 orchestrator 分類。
- 採納建議前：採納任何審查或 worker 的建議（含「可選」）前，依實際流程與使用者已知的運作情境、需求範圍查證，不只看程式上可不可能；每條防護寫得出它擋下的具體輸入；需求外的新增先問使用者；沒有實際產出就不推論效果。
- 修正輪：使用者直接要求的修正輪仍跳過 Changes review；改到 change 文件時，沿用 orchestrator-pm 非產品路線的需求對照到完成那幾步與第 9 節做前後對照，修改前由使用者看需求對照，修改後由 reviewer 審 diff（見 `requirements-comparison-and-progress-summary.md`）。
- manager 非產品路線：需求、方向與設計意見每列在內容後寫出處，沒有出處的標成主持者提議；異動決策每列寫對應的需求對照項（細節見 `manager-edits-skills.md`）。
