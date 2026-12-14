# context-init

A scaffolder that drops a file-based project-management framework, **Context**,
into a repository, so an agent reads the same plan, the same standing decisions
and the same review rules on every run instead of rediscovering them from chat.
One Python script, standard library only, no network access.

The backbone is scope, review plan, build, review build, close track. Humans
drive it with slash commands (`/start`, `/scope`, `/build`, `/close_track`, ...);
an agent can run a track start to finish by following the same command files.

Context was formerly called Conductor. It is not the Gemini CLI `conductor`
extension (`github.com/gemini-cli-extensions/conductor`), which uses a different
layout. If you have that extension installed, agents may read the wrong schema.

## Prerequisites

- `python3`: the only hard requirement.
- `git`: the track lifecycle is branch-per-track.
- Antigravity (`agy`): optional, see below.

## Install

```bash
git clone <this repo> context-init
cd context-init
./install.sh
```

`install.sh` symlinks `context_init` and `agy_headless` into `~/.local/bin`,
then warns if that directory is not on your `PATH`, if `python3` is missing, or
if `agy` is not installed. It never overwrites a real file already sitting at
either name.

## Quickstart

```bash
cd ~/my-project
context_init --name "My Project"
```

That writes `context/`, `tools/archive_track.py`, `tools/check_context.py`,
`.claude/commands/` wrappers, and a `CLAUDE.md` router. Existing files are never
overwritten, so it is safe to re-run.

Then open an agent and tell it to work through section 5 below. `example/` in
this repository is the full output of `context_init --name "Example Project"`.

## Migrating a project from Conductor

There is no migration script. For a small project: rename `conductor/` to
`context/`; rename every file and directory to snake_case (`current-status.md` to
`current_status.md`); delete `AGENTS.md`, `templates/` and `reviews/`; move
old reviews and proposals into `superseded/`; then run `context_init` to fill in
the missing files (commands, tools, `file_structure.md`) and fix links until
`python tools/check_context.py` passes.

## Antigravity and `agy_headless`

`agy_headless` is a non-interactive wrapper around the Antigravity CLI. It takes
a prompt file and a mode and writes the model's response to a file or stdout,
which is what makes Gemini reviews automatable:

```bash
agy_headless --mode=readonly --model gemini-4-carbon-high --prompt-file=plan_review.md  --output=out.md
agy_headless --mode=review   --model gemini-4-carbon-high --prompt-file=build_review.md --output=out.md
```

Modes:

- `--mode=readonly`: inspection only, in the real directory. A safety preamble
  forbids creating, editing or deleting anything, destructive git commands, and
  reading credentials. Use it for plan reviews.
- `--mode=review`: for build reviews, which must run the tests. The wrapper copies
  `--cwd` to a temporary directory (leaving out `node_modules`, `.venv`, build
  output and caches; change this with `--copy-exclude`), rewrites the prompt's paths
  to the copy, and runs the agent there. The agent may install dependencies from
  the lockfile, build, test and make probe edits. The copy is then deleted
  (`--keep-copy` keeps it). The real tree is never the working directory, and the
  wrapper compares `git status`, HEAD and refs of the real repository (and of git
  repositories nested up to two levels down) before and after, warning on any
  change.
- `--mode=edit`: implementation, in the real directory.

`--timeout` (default 3600 s; exit code 3) kills a stuck run. `--heartbeat`
(default 60 s) prints "still running" to stderr, because agy writes its answer
only at the end. Model ids come from `agy models`; the model lists in
`context/workflow.md` use them. Without `agy` on your `PATH` the framework still
works: run Claude reviews as subagents, or run the review prompts by hand.
`tools/review_prompt.py` writes the prompts for either.

## Regenerating the docs

`context_init` is the single source of truth. `README.md` and `example/` are
generated from it:

```bash
make regen    # rewrite README.md and example/ from the script
make check    # fail if either is stale
```

Edit `README.head.md` for this preamble, or the template constants inside
`context_init` for anything below the line. Never edit `README.md` directly.

---

