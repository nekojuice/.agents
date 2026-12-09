# Project Charter

> 狀態：已定稿（2026-12-09，使用者確認 manager run `2026-12-09-user-review-gate` 的待套用草稿時定稿）

## Purpose

維護一套個人 agent skill 包：研究 skill 在實際運作中的落差，並把可通用的規則實作回 skill 本文。

## Target state

- 每個 skill 的文字與實際運作一致；允許的偏離有明文記載。
- 每項 skill 修改都能追溯到一個觀察到的現象或使用者訴求。
- 同類 skill 之間不互相矛盾；需依情境區分的規則以適用條件分開寫明。

## Constraints

- **專案中立**：skill 本文與 manager 正式文件（`_charter.md`、`_status.md`、`_milestones.md`、`_backlog.md`、`_library/**`）不得出現任何外部專案的內容，包含路徑、專案名稱、範例、few-shot 程式碼。外部專案的材料只能存在 `_runs/` 之下。
- **先決策、後修改**：skill 異動先在 run 根目錄寫需求對照（`requirements-comparison.md`，標題固定「<主題>：需求與對照」），列出哪些元素要變、有哪些衝突；使用者看過定案的需求對照並指示後，才直接修改 skill 本文。異動決策（run 的 `changes/`）是 agent 內部文件，給審查當依據。修改後由 agent 派的 review worker 審 git diff，使用者不審 diff。待沖入區只放異動造成的 manager 記錄變化，經使用者檢查後才更新 manager 正式文件。
- 建立或修改 skill 時遵守 `create-skill-guide`：雙宿主調用設定、metadata、版本與時間戳。
- 規則改善以抽象、可重用的形式表達；具體案例只作為 run 內的追溯證據。

## Explicit exclusions

- 不在此處實作或修改任何外部專案。
- 不把單一專案的決策寫成 skill 規則。

## Authority

- PM authority：維護 `.manager`、拆解與分析 skill、撰寫需求對照與異動決策、使用者指示後直接修改 skill、派 review worker 審查修改、產出 manager 待沖入稿；見 `_library/decisions/manager-edits-skills.md`。
- Human authority：核可方向與需求對照，看過定案的需求對照後指示修改；核可 manager 待沖入稿。

## Success conditions

- 每個分支（factory、pm、文件）的訴求都已對應到具體 skill 元素，並有經使用者核可的沖入結果。
- 沖入後的 skill 本文通過專案中立檢查。
