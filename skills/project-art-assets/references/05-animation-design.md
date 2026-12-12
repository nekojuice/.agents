# 05 — Animation design

Method for each path: [06 scene](06-scene-method.md), [07 character](07-character-method.md); reusable techniques: [06a](06a-scene-techniques.md), [07a](07a-character-techniques.md); the project's own catalogue in `.art/techniques/` ([12](12-project-knowledge-base.md)). This chapter holds the rules both paths share.

## The model

- One seamless **idle** loop per unit, plus zero or more **events**.
- An event starts on idle frame 0 and its last frame leads into idle frame 0, so clips chain in any order: idle, idle, blink, idle, stomp…
- The event must end where the idle's phase lets it rejoin frame 0. Three ways work:
  - **Idle keeps running:** the event lasts a whole number of idle periods (beats, strides, breaths), so the idle phase at its end equals the start.
  - **Idle holds at frame 0:** the idle freezes at its phase-0 state for the event's length; any event length works.
  - **Continuous turn:** for an idle that rotates, the event adds the extra rotation that lands the end angle on idle frame 0.
- Every event effect rides an envelope that is zero at both ends, added onto the idle values rather than replacing them. Force the envelope to exactly zero a little before the end, so the last frame equals idle frame 0 rather than nearly equals it.
- Render both sides of the join from the same state values; a cross-fade at the tail hides a discontinuity instead of removing it.
- Motion moves, turns, scales, fades and swaps existing drawn elements. Nothing is redrawn per frame, which keeps line and colour versions identical.

## Design an event before animating it

1. Write the unit's **mood** (lazy, lively, focused, sulky…).
2. Write one sentence the viewer should understand ("the figure lifts, hesitates, sets back down").
3. List the focus, the state before and after, and the most visible change.
4. Define the **cause and result**: fixed object, acting object, force, contact point, how it settles. Warps, masks and high frame rates are means of showing a cause; they cannot supply a missing one.
5. Check the cause with a few key poses at real size before tuning timing.

## Event rules

- **A new cause, not a bigger idle.** Ask of every event idea: is this the idle made stronger? If yes, find a new cause; if none exists, the unit is idle-only. This is the most common mistake.
- **Force matches the mood.** Calm units get slow, soft, small changes. When an event reads weakly, change its subject or focus rather than adding impact.
- **One-way actions read; reversals read as rewinds.** A motion that goes out and comes back with no visible cause reads as "undo". When the action is naturally out-and-back (a twitch, a flinch), give the return its own cause or a clearly different speed — fast out, short hold, slow settle — and cold-read it; if it still reads as a rewind, drop it. A subject whose nature is a change of state (a game piece's move) conflicts with "ends where it started": decide the trade-off in the proposal.
- **The art's light and dark layout limits motion.** Before choreographing, map where the subject contrasts with the background in each pose; move it only within that area. Height can be shown by shadow offset instead of moving the subject.
- **Hold the key pose.** A short hold at the peak or extreme (a puff, a near-fall) makes the action readable; a constant motion reads as breathing.

## After each round of feedback

List the scene's elements and what each one moves with — camera, ground, figure, the figure's shadow, the frame — and write the change as a plan before editing. Misreading what an object is, or whom a shadow belongs to, breaks the motion logic; confirm identities first.

## Per-unit plan table

| Unit | Mood | Idle (period, motion) | Events (length, one-line intent) or idle-only reason |
| --- | --- | --- | --- |
