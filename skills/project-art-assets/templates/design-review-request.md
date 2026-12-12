# Review request — <set> animation design

You are reviewing the animation design of <a character | a set of scenes>, not code. Judge whether each unit's animation is acceptable as design and say what should change. Be concrete and critical.

## The subject

<Two or three sentences: what it is, its style, where it is used.>

## The animation model (fixed by the product owner)

- One seamless idle loop per unit and zero or more events; each event starts on idle frame 0 and leads back into it, so clips chain in any order.
- An event adds a new action or cause, not a bigger idle; calm units may be idle-only; no violent events in calm moods.
- Motion only moves, rotates, scales, fades and swaps existing drawn parts. <Limits, such as rotation limits.>
- <Variants and their relation.>

The plan with each unit's mood and intent: `<plan file>`.

## What you get

Frame sheets, one per unit: one block per clip (idle first), frames every 0.2 s, left to right; `t=` marks each row's start. Real clips are <fps> fps.

## Judge per unit

1. Mood fit of the idle and its motion level.
2. Each event: reads as its intended action; a new action, not an amplified idle; force fits the mood.
3. Set consistency; units too similar in motion.
4. Defects: detached or sliding parts, seams, symbols in odd places, jumps, unnatural deformation.
5. Missing: an obvious event that existing parts could make.

## Output

Markdown: an overall verdict (pass / pass with changes / fail); a table per unit (verdict, notes); numbered findings with unit, clip, severity (must-fix / should-fix / suggestion), what is wrong and the proposed change; what you could not judge from sheets. English, no padding.
