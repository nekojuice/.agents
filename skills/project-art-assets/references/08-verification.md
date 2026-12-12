# 08 — Verification

Three layers, recorded apart. A file that passes the numbers can still move unnaturally; an action that reads well can still have a seam.

## 1. Numeric checks (every clip)

Script: `scripts/check_chain.py`, `scripts/verify_set.py`.

| Check | Pass |
| --- | --- |
| Idle wrap: last frame → first frame difference | < 0.05 (mean absolute, 0–1 scale) |
| Event first frame equals idle frame 0 | exact |
| Event last frame → idle frame 0 difference | < 0.05, or no pixel off by more than 32 levels (lossy encoding drift) |
| Edge clear: nothing touches the canvas edge (transparent frames only; full-bleed frames skip it) | true |
| Outside the frame mask fully transparent (scene path) | true |
| Every manifest entry exists; every unit has every variant | true |

Keep one `render-evidence.json` per unit and variant in the run.

- **Compare against idle frame 0, not against "where the idle would be now".** An event that keeps the idle running underneath ends at the idle's phase for the event's length; unless that length is a whole number of idle periods, the clip only joins a player that resumes the idle mid-loop. The delivered rule is "any event, then idle from frame 0", so test exactly that.
- **Read what an inherited evidence file compared before trusting its pass.** A field such as "event end equals continuation start" proves the join to the running idle, not to idle frame 0. Rerun `check_chain.py` on the delivered files before stating that a set chains.
- **Check the encoded files, not only the renders.** Lossy encoding draws the same pose slightly differently in two clips: the mean difference can exceed the seam threshold while no pixel moves more than a few tens of levels. That is not a visible seam; a real pose or position change moves edges and peaks far higher, toward the full 255. The `--codec-noise` peak tolerance separates the two; record the values measured in the project in `.art/PROJECT.md`.

## 2. Cold read (every event)

A fresh agent that has not seen the plan describes each event from frame sheets ([template](../templates/cold-read-prompt.md)). When its description does not match the event's one-line intent, the event is not delivered.

- **Sheet size follows the motion.** Body-pose actions (a few degrees of tilt, a few percent of squash, a sigh) need large figures (about 300 px) at one frame per 0.2 s. Small symbol changes can use small cells at 0.1 s. At about 100 px the same poses all read as "just wobbling".
- When the moving part is small inside a wide scene (an appendage in a header), crop the sheet to that region so the part is shown at about the same size as a body pose would be.
- Tell the reader that each sheet is a different unit, or it invents a story across them.
- Cold-read at the proposal stage too: a rough small draft read cold before the user sees the proposal.
- When two rounds of parameter tuning do not change the reading, the reading itself is the problem: change the action, not the numbers.

## 3. Design review and real playback

- A design reviewer — read-only, fresh session — gets the plan and the frame sheets, not the host's conclusions ([template](../templates/design-review-request.md)).
- The host judges every finding independently against full-size frames, measurements and the cold-read record. Accept, partly accept or reject, each with a reason. Frame sheets sampled at 0.2 s hide peaks and timing; findings that rest on what a sheet cannot show are checked in playback before acting.
- Findings outside the rules (redrawing frames, joints the parts do not have) are rejected with the rule named.
- The report lists what the reviewer could not judge and who checks it ([template](../templates/review-report.md)).
- Last, play every clip at its delivery size, continuously, on the real background colours, and name the clips the user should look at closely.
