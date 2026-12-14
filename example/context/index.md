# Context Index

Router for agents working on Example Project. Paths are relative to this directory.

## Required reading (every agent, every task)

1. [`project.md`](./project.md): what this project is, safety invariants, non-goals.
2. [`current_status.md`](./current_status.md): what works right now.
3. [`file_structure.md`](./file_structure.md): where things live.
4. [`tracks.md`](./tracks.md): open and proposed tracks.
5. [`workflow.md`](./workflow.md): model tiers, lifecycle, review rules.
6. The open track's file in `tracks/`, in full, if one is open.

## Commands

| Command | What it does |
| :--- | :--- |
| `/start` | Read the required reading; one-sentence summary and up to three next steps. |
| `/scope <topic>` | Adjacency check, scoping conversation, written plan, plan review. |
| `/review_plan [track]` | Review a plan until a review has no major corrections. |
| `/build [track]` | Implement the approved plan, then review the build. |
| `/review_build [track]` | Review the diff against the plan. |
| `/close_track [track]` | Merge, update context, archive, reflect on the workflow. |

Each is defined in [`commands/`](./commands/); `.claude/commands/` holds wrappers.

## On demand

- [`decisions.md`](./decisions.md): standing decisions. Do not re-litigate without a track.
- [`tech_stack.md`](./tech_stack.md) and [`tools.md`](./tools.md): tooling and test commands.
- [`roadmap.md`](./roadmap.md): milestone sequencing.

## Deep storage (never loaded by default)

- [`history.md`](./history.md) and [`archived_tracks/`](./archived_tracks/): closed tracks.
- [`deferred/`](./deferred/): shelved ideas with named resumption triggers.
- [`reference/`](./reference/): external specifications and research.
- [`superseded/`](./superseded/): replaced drafts (provenance only).
