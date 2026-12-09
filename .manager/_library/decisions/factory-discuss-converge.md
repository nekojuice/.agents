# factory 討論與收斂

- Status: accepted
- Scope: orchestrator-factory
- Date: 2026-11-05，2026-12-08 補收斂檔、忠實記錄與先查再說
- Authority: 使用者明確指示（manager run `2026-11-04-next-skill-evolution` 的 `requirements-comparison-factory-closing-questions.md` §6–§8；2026-12-08 manager run `2026-12-08-provenance-and-self-decision` 的 `requirements-comparison.md` 與 Reply round 1）

## Decision

工廠模式的工作分三段：自由唯讀討論 → 行動前收斂（`converge`）＋可選的決策提問 → 行動流程。討論階段不把討論或查到的資料當成馬上要動工的計畫，也不在回覆結尾附決策區塊；只有在 propose 或其他真正的行動前，才找出需要使用者決定的問題並提問。只修改 `orchestrator-factory`，`discuss-first` 與 `need-ask-user-guide` 不改。

## How to apply

- 討論階段：專案檔唯讀，只寫 run 內檔案；出現第一個值得記錄的事項才建 run，純問答不建。
- 不需提醒就記錄：使用者說出或確認的決策寫入 `_memory.md` `## User decisions`，收斂但未確認的事項與值得保留的查詢結果寫入 `_notes.md`。
- 忠實記錄使用者的話：保留原話的主詞與範圍，不換成看似同義的詞；使用者陳述的原則即使這次用不到也記；沿用使用者自訂的用語時寫出理解請使用者確認，後續文件不自行重新定義；使用者描述結果的話不改寫成新的規則或指引。
- 提問前先讀 run 筆記、`.manager`（唯讀）與專案文件，套用 `need-ask-user-guide`；紀錄已定的事不問，與已記錄決策衝突的選項當成衝突提出。
- 先查再說：唯讀、低成本可查的先查完再回報；提出的風險寫明來源（實測、既有資料、程式推論）；標「未查證」是揭露查不到的部分，不能代替查證。
- manager 或 peer 送來要確認的點，在討論中記進 `_notes.md` 當開放議題，不原樣轉成決策清單。
- 討論回覆不附狀態回報與 Decisions needed 清單；`discuss-first` 的待議清單照舊。
- 討論出與 `.manager` 衝突或值得記錄的事項，在收斂或討論結束時寫成一份 manager 交接，多寫無妨，是否採用由 manager 決定。
- 收斂：使用者指示行動時進入；收斂寫成 run 內的 `_converge-NN.md`，對話只給路徑與摘要。第一張表放有使用者依據的項目（使用者原話，或 agent 提議經使用者同意），第二張表放目前沒有使用者依據的項目，每列標「告知、預設採用」或「需決定」，每列寫來源；只有阻擋行動且紀錄定不了的列為「需決定」，每題一定附推薦選項；可為零題。行動所依的早期設計（前一輪收斂、已歸檔的 change、沿用的腳本等）逐項查使用者依據，沒有的放第二張表；早期定案與後來的決定衝突時列為「需決定」（見 `design-provenance-disclosure.md`）。
- 收斂後停下等使用者開始行動，零題也一樣；只有使用者已授權「沒問題就開始 propose／派工」這類語意，或 run 帶自動化授權時才直接進行。
- 狀態回報只在進入工廠模式、進入收斂、階段轉換、人閘、stop-for-human 與使用者詢問時輸出。進入工廠模式就直接討論時，狀態區塊不帶 Decisions needed；進入收斂時，Decisions needed 只指向收斂檔的「需決定」列，不在對話重貼。
- 自動化 run 的設計段取代討論與收斂，不受本決策影響。
