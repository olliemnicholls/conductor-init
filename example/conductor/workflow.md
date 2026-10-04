# Workflow

## Track Lifecycle

`proposed → active → in-review → done → archived`

- **One top-level track active at a time**: Prevents context contamination and unreviewed drift.
- **Branch-per-track**: Cut `track-<name>` immediately upon Phase 0 sign-off.
- **Fast-forward merge**: Merge into `main` (`git merge --ff-only track-<name>`) upon Phase F sign-off.

## Review Rules & Model Strategy

| Step | Model Tier | Gate & Method |
| :--- | :--- | :--- |
| **Plan Authoring** | Gemini 3.1 Pro (High) | Uses `templates/plan-prompt.md`. High context window reads decisions and codebase. |
| **Phase 0 Pre-Review** | Claude Opus 4.6 (Thinking) | Re-derives from Motivation. 2 shape halts = scoping halt. |
| **Implementation** | Gemini 3.8 Flash / Claude Sonnet | Granular execution on branch. Passes tests. |
| **Phase T (Tests)** | Same as Builder | Mandatory for Med+. Covers failure paths and fallbacks. |
| **Phase F Post-Review** | Gemini 3.1 Pro / Claude Opus | Checks `git diff main..HEAD` against Phase 0 spec via `agy_headless --mode=readonly`. |

## Key Guardrails

1. **Motivation Traceback**: Motivation is written first and load-bearing. Every goal and non-goal traces back to it.
2. **Two-Shape-Halt Rule**: 2 consecutive shape-level Phase 0 halts trigger a mandatory scoping conversation.
3. **Phase F One-Pass Rule**: If Phase F cannot be resolved in one pass, Phase 0 is reopened.
