# manager 可修改 skill 本文

- Status: accepted
- Scope: 本 repo
- Date: 2026-10-19，2026-10-20 修訂流程，2026-11-02 流程移入 skill，2026-12-08 修改前加異動彙總表，2026-12-09 更正使用者關卡：修改前看需求對照、diff 由審查負責，異動彙總表拿掉
- Authority: 使用者明確指示（2026-12-08 部分：manager run `2026-12-08-provenance-and-self-decision` 的 `requirements-comparison.md` E19–E24 與 Reply round 1；2026-12-09 部分：manager run `2026-12-09-user-review-gate` 的 `_run.md` 使用者原話與 `requirements-comparison.md` § 2）

## Decision

orchestrator-pm 的「不實作產品」規則針對程式實作。本 repo 的產品是 skill 文字，skill 修改不屬程式實作，由 manager session 直接修改 skill 本文，不需另開 factory。

## How to apply

- 流程依 orchestrator-pm 的 Non-product route 與 `references/non-product-route.md`：需求對照、逐輪定案、異動決策、使用者看過定案的需求對照並指示後修改、審查、完成報告、擬稿與沖入、commit 與收尾。需求對照與審查為預設步驟。
- 需求對照：需求、方向與設計意見每列在內容後寫出處，沒有出處的標成主持者提議；列題前依 `need-ask-user-guide` 篩掉能自行決定的，受管對象本來就該規定的寫成方向，零題可以；使用者提的新設計先對照現有規則，只給達到所說效果的最小機制，使用者的舉例不列成新項目。需求對照是修改前給使用者看的文件，也是使用者的關卡；檔名、固定標題、觸發與辨識見 `requirements-comparison-and-progress-summary.md`。
- 異動決策（`changes/`）是 agent 內部文件，給審查當依據。
- 修改後由 agent 派的 review worker 審 diff，使用者不審 diff；審查通過或依規定略過後，向使用者報告改了什麼與審查結果。2026-12-08 曾規定修改前給使用者看 `changes/_summary.md` 異動彙總表，2026-12-09 依使用者更正拿掉：那是單次複雜任務提出的要求，不是正式規範，也不能當修改前的判斷依據；管理層報告改為進度總覽，只在使用者問狀態時給。
- 修改後、派審查前，主持者逐列對一次定案的需求對照；這是自查，不取代審查。
- 寫入時遵守 `create-skill-guide` 與專案中立規則。
- 本 repo 的 library 保存 skill 元素對照（`_library/skills/`），屬路線第 7 節的拆解紀錄：修改後依新本文重拆並列入擬稿。
- skill 與 manager 正式檔分開 commit。
- 寫入 skill 本文以外的程式或設定，仍依一般 PM 邊界處理。
