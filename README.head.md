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

