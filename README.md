# conductor-init

A scaffolder that drops a file-based project-management framework into a
repository, so an agent reads the same plan, the same standing decisions and the
same review gates on every invocation instead of rediscovering them from chat.
One Python script, standard library only, no network access.

This is **not** the Gemini CLI `conductor` extension
(`github.com/gemini-cli-extensions/conductor`). It borrows that project's
`conductor/` directory convention and the word "track", and diverges from there:
flat `tracks/<name>.md` files rather than per-track folders, explicit Tier 1/2/3
token budgets, and Phase 0 / Phase T / Phase F review gates. The two layouts are
not compatible — if you have that extension installed, agents will read the
wrong schema. Pick one.

## Prerequisites

- `python3` — the only hard requirement.
- `git` — the track lifecycle is branch-per-track.
- Antigravity (`agy`) — optional, see below.

## Install

```bash
git clone <this repo> conductor-init
cd conductor-init
./install.sh
```

`install.sh` symlinks `conductor_init` and `agy_headless` into `~/.local/bin`,
then warns if that directory is not on your `PATH`, if `python3` is missing, or
if `agy` is not installed. It never overwrites a real file already sitting at
either name.

## Quickstart

```bash
cd ~/my-project
conductor_init --name "My Project"
```

That writes `conductor/`, a `tools/archive_track.py` helper, and `CLAUDE.md` +
`AGENTS.md` routers at the repository root. Existing files are never
overwritten, so it is safe to run in a repository that already has a
`CLAUDE.md`, and safe to re-run.

Then open an agent and tell it to work through section 5 below — define the
mission and the safety invariant, record the test command, sequence the
milestones, draft track 01. That checklist is written as agent instructions, so
it needs nothing from you beyond answering questions.

`example/` in this repository is the full output of
`conductor_init --name "Example Project"`, committed so you can read what you
are about to get.

## Antigravity and `agy_headless`

`agy_headless` is a non-interactive wrapper around the Antigravity CLI. It takes
a prompt file and a mode and writes the model's response to a file or stdout,
with no interactive prompts — which is what makes the Phase 0 and Phase F review
gates automatable:

```bash
agy_headless --mode=readonly --prompt-file=review.md --output=verdict.md
```

`--mode=readonly` prepends a safety preamble that forbids the agent from
creating, editing or deleting anything, from running destructive git commands,
and from reading credentials. Use it for every review gate; `--mode=edit` is for
implementation.

The model names in `conductor/workflow.md` are exactly `agy_headless`'s
documented `--model` options, so that table is live rather than aspirational.
Without `agy` on your `PATH` the framework still works — you just run the review
gates in whatever agent you have, by hand.

## Rough edges

- Archiving a track inserts a narrative entry in `conductor/history.md` but does
  not update the `Track Index` table that file ships with. Either maintain the
  table by hand or delete it.
- Archiving the last track in a `tracks.md` section leaves that section empty
  rather than writing `None.` back.

## Regenerating the docs

`conductor_init` is the single source of truth. `README.md` and `example/` are
generated from it:

```bash
make regen    # rewrite README.md and example/ from the script
make check    # fail if either is stale
```

Edit `README.head.md` for this preamble, or the template constants inside
`conductor_init` for anything below the line. Never edit `README.md` directly.

---

# Conductor: Executable Project Management for Agentic Software Engineering

> **A File-Based Operating System for Autonomous Pair Programming**  
> *Distilled from 14+ feature tracks, 500+ tests, and hundreds of human-agent collaboration hours.*

---

## 1. Overview & Philosophy

When pairing with frontier LLMs (Gemini Pro, Claude Opus/Sonnet), standard agile boards fail
because they live outside the model's context window, and raw chat fails because conversational
drift silently dilutes safety rules.

**Conductor treats project management as executable prompt engineering.**

It establishes a file-based operating system inside the repository to neutralize the
**Three Failure Modes of Agentic Coding**:

1. **Context Poisoning**: Mitigated by **Progressive Disclosure** (Tier 1 core context stays under ~1,200 tokens; deep historical references are never loaded by default).
2. **Hallucinated Scope**: Mitigated by the **Single-Active-Track Invariant** and **Load-Bearing Motivations** (written first; every goal and non-goal must trace back to Motivation).
3. **Review Drift**: Mitigated by the **Architect -> Builder -> Inspector** division, branch-per-track isolation, and mandatory Phase 0/Phase F review gates.

---

## 2. The 3-Tier Architecture & Token Budgets

Every file in Conductor has a strict token budget and purpose:

### Tier 1: Core Context (~1,200 tokens total - ALWAYS READ BEFORE ANY TASK)
- `conductor/project.md`: Core mission, primary safety invariant (the "Never Ever" rule), and explicit non-goals.
- `conductor/current-status.md`: Strictly present-tense operational state (what works right now, active test counts).
- `conductor/tracks.md`: Active router showing which track is open `[x]`, proposed `[ ]`, or paused.
- `conductor/tracks/<name>.md`: The granular implementation plan for the active track.

### Tier 2: Consult On Demand (Read ONLY when the specific task requires it)
- `conductor/decisions.md`: Standing architectural invariants and non-negotiable system rules (never re-litigate without an explicit track).
- `conductor/workflow.md`: Rules of engagement, review protocols, testing rules, and model division.
- `conductor/tech-stack.md`: Languages, runtime flags, dependencies, and environment constraints.
- `conductor/tools.md`: Commands for test runners, CLI automation, and headless execution (`agy_headless`).
- `conductor/roadmap.md`: Strategic milestone sequencing (M1..MN).
- `conductor/reviews/`: Standardized checklists for Phase 0 (pre-review), Phase F (diff review), and scoping conversations.

### Tier 3: Structured Supporting Directories (Deep storage - NEVER loaded by default)
- `conductor/archived-tracks/`: Shipped track specifications.
- `conductor/history.md`: Chronological narrative log of shipped milestones.
- `conductor/deferred/`: Shelved features or experiments with named resumption triggers.
- `conductor/reference/`: External specifications, research papers, and technical surveys.
- `conductor/superseded/`: Historical drafts and replaced designs (provenance only).

---

## 3. The Universal Protocols

### 3.1 The Track Lifecycle & Shape
A **track** (`conductor/tracks/<name>.md`) is the atomic unit of feature development:
`proposed -> active -> in-review -> done -> archived`

Every track file follows a strict schema:
1. **Motivation**: Exactly 1 concise paragraph explaining why the track exists and what problem it solves. Written first and load-bearing.
2. **Implementation Overview**: Exactly 1 concise paragraph detailing architecture and touched subsystems.
3. **Success Criteria & Invariants**: Measurable goals, explicit non-goals, and safety invariants.
4. **Complexity Justification**: Rated `Low | Med | High | Very-High` against risk (floored at High if touching bulk ops, privilege boundaries, or unproven algorithms).
5. **Dependency Check**: Citations to `decisions.md`, past tracks, or code proving every assumption is settled. Unresolved dependencies halt drafting and trigger a scoping conversation.
6. **Execution Phases**:
   - **Phase 0**: Pre-Review & Branch Creation (`git checkout -b track-<name>`).
   - **Phase 1..N**: File-level granular implementation steps.
   - **Phase T**: Mandatory failure-path and fallback tests (must pass before Phase F).
   - **Phase F**: Post-Review against `main..HEAD` diff, fast-forward merge (`git merge --ff-only`), and writeup.

### 3.2 The Model Division (Architect -> Builder -> Inspector)
- **Scoping & Plan Authoring**: **Gemini 3.1 Pro (High)** digests documentation trees and codebase context using `templates/plan-prompt.md`.
- **Phase 0 Pre-Review**: **Claude Opus 4.6 (Thinking)** conducts an adversarial review re-deriving the plan from Motivation using `reviews/phase0-review-template.md`. Two consecutive shape halts trigger a scoping conversation.
- **Implementation & Phase T**: **Gemini 3.8 Flash (High)** / **Claude Sonnet 4.6** executes the approved plan headlessly or interactively on the branch and verifies tests pass.
- **Phase F Post-Review**: **Gemini 3.1 Pro** / **Claude Opus** inspects `git diff main..HEAD` against the Phase 0 spec via `agy_headless --mode=readonly`.

### 3.3 The Nested Workspace Pattern (For Open-Source Repositories)
When publishing an open-source tool while keeping conductor planning private:
- Outer Workspace (`<project>-workspace/`): Private Git repo tracking `conductor/`, `SPEC.md`, review logs, and tools.
- Inner Package (`<project>-workspace/<repo>/`): Clean public Git repo containing package code, `pyproject.toml`, clean `README.md`, and tests.

---

## 4. CLI Usage: `conductor_init`

### Initializing a New Project
```bash
# Run inside your project root or workspace:
conductor_init --name "My Project Name"

# Or specify a target directory:
conductor_init --name "My Project Name" --target-dir /path/to/project
```

### Options
- `-h, --help`: Print this full Conductor Framework README & Agent Playbook.
- `--help-short`: Show concise command-line flags and argument syntax.
- `--name NAME`: Human-readable project name (default: "My Project").
- `--target-dir PATH`: Directory to initialize (default: current working directory).

---

## 5. Agent Post-Initialization Checklist

If an AI agent initializes a repository using `conductor_init`, it MUST immediately execute the following steps:

1. **Define Core Mission & Safety Floor**:
   - Open `conductor/project.md` and define the project mission.
   - Open `conductor/decisions.md` and define Decision 1: the **Primary Safety Invariant** (the catastrophic failure state the tool must NEVER allow: e.g. data loss, silent crashes, or credential leakage).
2. **Configure Tech Stack & Testing**:
   - Open `conductor/tech-stack.md` and document language versions, package manager, and dependencies.
   - Open `conductor/tools.md` and record the exact automated test command (e.g. `pytest`, `cargo test`, `npm test`).
3. **Sequence Milestones**:
   - Open `conductor/roadmap.md` and sequence Milestones M1 through MN.
4. **Draft Track 01**:
   - Use `conductor/templates/plan-prompt.md` to draft `conductor/tracks/01-scaffolding.md`.
5. **Conduct Phase 0 Review**:
   - Use `conductor/reviews/phase0-review-template.md` to sign off on Track 01, cut the first git branch, and begin implementation!

