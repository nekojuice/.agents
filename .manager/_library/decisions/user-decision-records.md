# 使用者決定的記錄正本

- Status: accepted
- Scope: orchestrator-factory
- Date: 2026-12-08
- Authority: 使用者明確指示（run `2026-12-07-factory-feedback-intake` 的 `skill-change-summary-decision-recording.md`，使用者核可「方向可以」；manager run `2026-12-08-provenance-and-self-decision` 的 `requirements-comparison.md` E7、C3 與 Reply round 1）

## Decision

使用者的決定以 run 檔與 manager 文件為正本，agent 平台的本地記憶只作輔助，不能是唯一紀錄。

## How to apply

- factory 的 `_memory.md` 指 run 裡的檔案，不是 agent 平台的本地記憶。
- 工作區有 manager 時，使用者確認、影響方向或範圍的決定照常寫進給 manager 的交接，以 manager 文件為正本；在既有那一句補上，不另加重複的規定。
- 不改：skill-feedback-notes 不另提醒「不要只寫本地記憶」；need-ask-user-guide 不改。
