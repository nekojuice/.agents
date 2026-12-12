# 01 — Planning and reading the source

## The asset's role in the product

Write these down before any design; every later judgement is made against them. Start from `.art/PROJECT.md` ([12](12-project-knowledge-base.md)): placements and specifications already settled there are taken as given, and a change to one is a user decision.

- **What it replaces or fills:** the interface element or placement (an icon tile, an empty state, a splash, a sticker).
- **Display size and shape:** the size it is seen at, the outline it must fit, the anchor point, what is cropped or masked.
- **What must stay recognisable the whole time:** the subject that may never be covered, shrunk away or lost against the background.
- **Where else it is used:** app, web, print, advertising — this decides the variants (line and colour, light and dark backgrounds).
- **Who consumes the files:** the developers who load them need the delivery specification in [09](09-delivery-to-the-app.md).

Check each key pose by putting it back into the placement at the real size. Read app code (read-only) when that is where the size and placement are defined.

Record the frame type: **transparent** (a figure or a masked shape; nothing may touch the canvas edge) or **full-bleed** (an opaque rectangle such as a header; the canvas edge is the frame).

## Units and layers of meaning

- A **unit** is the smallest thing delivered and named: one expression, one scene. Every unit has every variant.
- Describe the subject in layers when it has them, and let the folders follow: for a character, the fixed base form, the swappable features and expressions, the symbols that carry mood (sweat drops, sparkles, question marks).
- While reading the source, classify every cell: **finished unit**, **part or base**, **reference** (turnaround, notes), **unused concept**. Parts go to the parts library, not the unit list.
- A name whose spelling is undecided gets a lowercase ID that avoids the disputed letters.

## Reading the source

1. View the whole sheet small, then cut it into regions and read each cell at full size.
2. Write what is visible apart from what you infer.
3. List unfinished cells and open decisions.
4. Confirm the identity of every object whose identity drives motion (is that line a running track or a ground stripe; whose shadow is that). Ask the user when an identity changes the motion logic.
   Creative gaps — which expression a faceless cell gets, how an unfinished drawing ends — are the host's to decide and record. An unreadable label is recorded as open; ask only when it changes the unit list.
5. Summarise the art's intent in a few lines before talking about production.

## Stages and checkpoints

- The order is: complete → file as assets → split into parts → animate → preview → final. Completing and filing belong to the same first stage.
- **Sample first.** One unit goes through the whole chain — generation, judging, processing, filing at its planned path — and reaches the user's phone. Mass production starts after the user confirms the direction.
- **The sample represents the set.** For still assets one unit is enough. For animation, a single simplest unit tells the user nothing; the sample is a group covering the set's range of moods and parts.
- **Proposal, preview, final.** A proposal checks the idea and the visible change; a preview checks the picture and motion at real size; only the final round spends effort on full layering and high-quality parts.
- **Hold the round goal.** Each report checks progress against the round's goal (for example "every scene at draft level"); later stages are not scheduled early.
- Every animation draft designs the idle and the events together.

## The asset plan

Use [the template](../templates/asset-plan.md). It names the path (scene or character), the units with mood and intent, the stages kept, the gates, the allowed writes, the deliverables and the verification. Animation plans add, per unit: idle period, idle motion, each event with its one-line intent, or "idle only" with the reason.
