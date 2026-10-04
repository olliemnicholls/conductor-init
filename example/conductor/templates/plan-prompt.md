# Plan Creation Prompt Template

Use this prompt template when invoking Gemini 3.1 Pro to draft an initial track plan.

```markdown
You are drafting a new track plan for Example Project.

Before drafting, review:
- `conductor/project.md`
- `conductor/decisions.md`
- `conductor/workflow.md`
- `conductor/current-status.md`
- Relevant source code.

CRITICAL RULES:
1. Ground reuse claims directly in source code.
2. Motivation is written first and load-bearing.
3. Unresolved load-bearing dependencies halt drafting and trigger a scoping conversation.
4. Complexity floor: risk-bearing surfaces are floored at High.

TRACK SHAPE TO PRODUCE:
# Track: <name>
Status: proposed
Complexity: <Low | Med | High | Very-High>
Parent track: none

## Motivation
(1 concise paragraph: why this track exists, what problem it solves, why now.)

## Implementation Overview
(1 concise paragraph: high-level architecture, subsystems touched, key mechanisms.)

## Success Criteria & Invariants
- Concrete measurable goals
- Explicit Non-Goals
- Safety Invariants

## Complexity Justification
(Required for Med+.)

## Dependency Check
(Citations to decisions.md, prior tracks, or code.)

## Plan
### Phase 0: Pre-Review & Branch Creation
### Phase 1..N: Implementation Steps
### Phase T: Tests
### Phase F: Post-Review, Merge & Writeup
```
