# /scope <topic>

Turn a topic into an approved plan. Tier: see `workflow.md` (standard, or large for
High and xHigh). A human is expected in the loop; in an unattended run, follow the
"Without a human" rule in `workflow.md`.

## 1. Clarify

Read the required reading. If the topic is ambiguous, ask what you need to restate
it in two sentences, and confirm the restatement.

## 2. Pre-scope adjacency check

Before any design talk, look for existing work that should shape this track:
`file_structure.md`, `roadmap.md`, `decisions.md`, `history.md`, `archived_tracks/`,
`deferred/`, `reference/`, and the source code (grep, then read). When an earlier
component, plan or design already covers related logic, read it in full and build on
it. Do not start from scratch.

Present a table: **Prior thing | Relationship (reuses / extends / conflicts / informs)
| Implication**. If nothing is relevant, say so and name what you searched.

## 3. Outline and questions

Give a short outline of the approach, then the first round of questions. Ask as many
rounds as the track needs; do not guess. Rules:

- Pin down the **motivation** first, especially where the track belongs to a larger
  plan in the roadmap. Ask until it is clear.
- When in doubt, offer default suggestions derived from the motivation.
- Cover what is not obvious: non-goals, the simplest alternative (including doing
  nothing), failure modes, how it will be tested, reversibility, effects on other
  components.
- The user decides. Give a recommendation with each question.

## 4. Write the plan

When the questions are settled, copy `tracks/_template.md` to `tracks/NN_slug.md`
(next free number, snake_case) and fill it in:

- Motivation first, high level, so every later reader sees why.
- Complexity with one sentence of justification.
- Phases that are granular, motivated and clear enough for a mini or standard model
  to build without guessing. Cite the adjacency findings in the steps (the `Reuse:`
  field). Every phase ends with a `Verify:` line.
- If the track depends on outside platforms, libraries or APIs, keep the template's
  optional "Verify assumptions" first phase, and list in it every fact a later phase
  relies on. Otherwise delete it.
- Anything that should become a standing decision is noted in the relevant phase;
  `decisions.md` itself changes only with the user's yes.

Add the track under **Proposed** in `tracks.md`.

## 5. Review

Run `/review_plan` on the new file. Repeat until a review has no major corrections
(see `workflow.md`). Then set `Status: approved`.

## 6. Stop

Tell the user the track is approved and name the file. Offer to commit the plan to
`main` (`/build` needs a clean tree). Do not start building.
