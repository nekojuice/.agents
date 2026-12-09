# 正式環境腳本與使用者指定值

- Status: accepted
- Scope: opsx-propose-guide、opsx-apply-guide、orchestrator-factory
- Date: 2026-12-08
- Authority: 使用者明確指示（manager run `2026-12-08-e2e-boundaries` 的 `requirements-comparison.md` R4–R6、R8 與 Reply round 1、2）

## Decision

會改正式環境的腳本是 change 的交付物，放在專案內、隨程式交付；使用者指定的值就是該處的全部內容。

## How to apply

- 會改正式環境的腳本（例如資料庫異動腳本）：tasks 依專案前例把它放在專案內、隨程式交付，不放工作流程的工作資料夾（例如 orchestrator 的 run）。誰寫它與它放哪裡是兩件事。factory run 不放產品程式，也不放這類腳本。
- 請使用者執行這類腳本時，驗證清單的該項先寫它改什麼、為什麼，再給指令。
- 使用者指定了某處的值，就以它為該處的全部內容，不自行保留其他既有預設；不保留是代使用者做的決定，照 `opsx-propose-guide` 的假設揭露雙軌揭露。
- 暫不訂規則：設計或提案指定「結案時做」且需要改程式的事項，目前只記為觀察，再出現時再議。
