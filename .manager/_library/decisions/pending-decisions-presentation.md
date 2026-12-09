# 待決事項呈現

- Status: accepted
- Scope: 本 repo 的 skill
- Date: 2026-10-20，2026-12-08 補收斂檔的指向
- Authority: 使用者明確指示

## Decision

檢查點回報的待決事項依 need-ask-user-guide 呈現，正本在該 skill。

## How to apply

- 決策區只列阻擋流程且尚未記錄的事項。
- 已記錄但仍阻擋的事項列為阻擋項並指向紀錄，不降為提醒；例外是 factory 進入收斂時，Decisions needed 只指向收斂檔 `_converge-NN.md` 的「需決定」列，不在對話重貼清單。
- 提醒另列。
- 人工驗證或審查清單只收需要人判斷的項目，排除自動測試已涵蓋者與簡單邏輯檢查；畫面驗收依畫面彙整。
- 需要使用者釐清的審查結果，orchestrator 先依資訊來源優先序自行判斷，無法判斷的才彙整成一份清單交使用者。
- factory 只在行動前的收斂階段呈現決策清單，寫在收斂檔，每題一定附推薦選項；討論回覆不附決策區塊，直接進討論時的狀態區塊也不帶 Decisions needed（見 factory-discuss-converge）。
