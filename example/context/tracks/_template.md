# Track NN: <name>

Status: proposed

<One or two sentences: what this track delivers.>

## Motivation

<Why this track exists, what it enables, where it sits in the roadmap. Every phase
below must trace back to this.>

## Complexity

<Low | Medium | High | xHigh>: <one sentence: why, and the main risk.>

## Phases

<!-- Optional first phase, for a track that depends on outside platforms, libraries
or APIs (versions, commands, manifest keys, third-party page structure). Delete it
otherwise. -->
### Phase 1: Verify assumptions

Goal: replace what this plan assumes about <platforms> with checked facts before any code depends on them.

- Fill in the table from official docs, a throwaway experiment outside the repo, or the live system, not from memory. Record it in this file. Why: a wrong assumption is expensive once code depends on it.
- If any answer contradicts the plan, stop and ask the user. Do not work around it silently.

| Assumption | Answer | Evidence |
|---|---|---|
| <version, command, API or behaviour a later phase relies on> | | |

Verify: every row has an answer and evidence (a URL, or a command and its output).

### Phase 2: <name>

Goal: <one sentence>

- <file-level step>. Why: <reason>. Reuse: <existing code or doc this builds on, or "none found">.

Verify: <the tests and checks that show this phase is done>

### Phase 3: <name>

## Review log

<!-- Appended by /review_plan and /review_build. One entry per review:
`- **Plan review round N** (<date>). Reviewer: <model>. Verdict: **MAJOR** or **NO MAJOR**.`
(or `Build review round N`), then the major and minor corrections and how they were
handled. A user override is logged as `- **Approval by user override** (<date>)` with
the reason. -->


## Completion report

<!-- Written by /build after the build review passes: what shipped, deviations from the plan, follow-ups. -->
