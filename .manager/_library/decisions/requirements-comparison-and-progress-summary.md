# 需求對照與進度總覽

- Status: accepted
- Scope: orchestrator-pm、orchestrator-factory、orchestrator-helper
- Date: 2026-12-09
- Authority: 使用者明確指示（manager run `2026-12-09-user-review-gate` 的 `_run.md` 兩則使用者原話與 `requirements-comparison.md` § 2 定案方向）

## Decision

非實作型、會改動既有對象（skill、文件、規則集）的任務，修改前給使用者看的是需求對照：它是語意層面的 diff 預覽，是使用者判斷修改的依據，也是修改前的使用者關卡。git diff 不給使用者看，由 agent 修改後派的 review worker 審查。管理層報告另稱進度總覽，只用來快速掌握目前狀態，不是判斷依據，也不是關卡。兩份文件 manager、factory、helper 都可用；規則與範本的正本在 orchestrator-pm `references/non-product-route.md` § 9，factory、helper 引用。

## How to apply

- 需求對照：檔名 `requirements-comparison.md`，放 run 根目錄，標題固定「<主題>：需求與對照」（英文「<Topic>: requirements and comparison」），照抄、不改名。內容是哪些元素要變、有哪些衝突。第一次修改前一定先寫，不等使用者要求；單一目標、需求清楚的小改可略過，此時以使用者的原始要求為依據。所有待決項目定案、使用者指示後才做第一處修改；中途新需求加一輪回覆、更新對應的列。
- 進度總覽：檔名 `progress-summary.md`，放 run 根目錄，標題固定「<主題>：進度總覽」（英文「<Topic>: progress summary」），由範本產生。每列一處變更，對到需求對照的列號，只多一行說明與目前階段，不含現行或擬改條文。只在使用者問狀態（進度、現況、做到哪、還剩什麼）時寫或更新；不主動產生，階段結束也不附。
- 辨識：問內容（會改成什麼、衝突、對不對、修改前先給我看），或用「異動表、差異比較表、需求比較、彙總表」這類鬆散叫法，指需求對照；問狀態指進度總覽。分不清時：還沒開始修改給需求對照；已在修改或改完給進度總覽並附需求對照路徑。交出任一份時，訊息第一句寫它的固定標題。
- 修改後：review worker 依 diff 審查；審查通過或依規定略過後，向使用者報告改了什麼與審查結果，略過時寫明原因。使用者不審 diff。異動決策（`changes/`）仍是 agent 內部文件，給審查當依據。
- factory：非專案任務會改動既有對象時，先寫需求對照並停下等使用者看過（人閘表一列）；計畫路線的計畫寫在需求對照之後；修正輪改到 change 文件時同樣沿用。helper：同類任務先寫需求對照給使用者看。兩者都不套用 PM 專屬部分（狀態變更、`findings/`、manager 影響）。
- 2026-12-08 曾訂的「異動彙總表」（`changes/_summary.md`，修改前給使用者看）不再使用：使用者說明那是單次複雜任務提出的要求，不是正式規範。
