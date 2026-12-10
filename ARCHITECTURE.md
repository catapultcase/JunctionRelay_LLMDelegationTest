# JunctionRelay_LLMDelegationTest

A suite beside [LLMSpeedTest](../JunctionRelay_LLMSpeedTest/ARCHITECTURE.md) (how fast) and
[LLMAgentTest](../JunctionRelay_LLMAgentTest/ARCHITECTURE.md) (whether the answer is usable). This one
asks **whether a subagent is worth it**: the same task, run by the coordinator alone, with a
worker on another box, and with a second sequence of itself, scored on time, tokens and how many
**planted** defects each run finds.

It exists to decide hardware roles with data: is a separate dense box ever a gain beside a
bigger, slower coordinator, or is another sequence of the coordinator simply better?

## How a case works

A case file (`cases/*.json`) names a source, a task, the conditions, and the defects to plant.
The source is a folder in this repo (`fixtures/examplelab`, a fictional lab's docs: 94 pages,
pinned by this repo's own history) or, with `source_commit`, any git repo at that commit.

| Step | Command | What it does |
|---|---|---|
| Plant | `./delegate.py plant cases/<case>.json` | copies the source (or clones it at its commit) into a temp dir OUTSIDE this checkout (`$TMPDIR/llm-delegation-<case>-<hash of the checkout>/repo`), plants each defect, checks every key occurs exactly once, and replaces the git history with one commit |
| Run | `./delegate.py run cases/<case>.json [--agent worker=<name>]` | every condition x `--repeats` (default 2), each in a real OpenCode TUI under tmux; resumable |
| Score | `./delegate.py summary cases/<case>.json` | the table: wall time, planted defects found (and how many the worker itself found), tokens |
| Post | `./delegate.py post cases/<case>.json [--repeats N] [--dry-run]` | one JR row-set per coordinator, through JunctionRelay_LLMSuiteKit's `jrsuite`; `--dry-run` prints the rows |

A **plant** is one string swapped for a wrong one (`old` -> `new`), detectable only by reading: the
page, or a sibling page, still states the right value. `key` is a string that appears in an answer
only if the defect was reported; it must be unique in the scratch repo. `cross_half: true` marks a
defect whose two sides sit in different halves of a delegated split - it is caught only if the
coordinator merges properly, so it measures what delegation costs in quality.

A **condition** is a sentence appended to the task: do it alone, or hand a named part to a named
subagent. The shipped cases name it by placeholder: `{worker}` (a worker on another box) and
`{self}` (a second sequence of the coordinator), filled from `--agent worker=<name>` and
`--agent self=<name>` (defaults `worker` and `self-worker`) with your OpenCode subagents' names. Conditions are forced, not left to the coordinator's judgement - the question is what
each arrangement can do, not what the model would pick.

## Roles

| Role | Box |
|---|---|
| Runner | any OpenCode v2 client machine: it reads OpenCode's own database, `~/.local/share/opencode/opencode.db` |
| Coordinator | whatever `model` OpenCode's config names |
| Workers | OpenCode subagents by name, passed with `--agent`: one served by another box, and one that is a second sequence of the coordinator |

Results are local (`results/<case>/`, gitignored: they quote the source repo). `RESULTS.md` is the
record of each round.

## Posting to JunctionRelay

Two columns per condition, in the case's order: `<cond>_found` (% of plants in the final answer)
and `<cond>_time` (s, wall). Each is the median over the repeats; per-run values, n, median
coordinator out/reasoning tokens and `worker_found` ride `configJson`.

- ⛔ **One tab per case**: suite key `LLMDelegationTest/<case>`, version `SUITE_VERSION` in `delegate.py`, name `JR Delegation Test: <case>`,
  family `delegation`. JR keys a row on model + setup and a cell on the metric, so two cases
  under one key would share cells and the newer would silently replace the older.
- ⛔ **All or nothing per coordinator.** No row until every condition has `--repeats` finished runs
  (default 2). A timeout or length run blocks it: delete its `.json` and rerun.
- **Setup** is the coordinator's: its provider's `baseURL` (OpenCode config, saved in each run
  since 2026-10-11) matched to a `labtargets` target, then that server's own report. `thinking`
  is the `reasoningEffort` OpenCode sent. No match, no fields.
- ⚠️ **Post right after the round.** The setup is read from the server at post time; a box no
  longer serving the model gives no setup fields.

## What a run records

From the session database, never from the screen: wall time (the user message to the last
assistant turn's completion), the coordinator's tokens (in, cached, out, reasoning), tool calls,
each worker's model, tokens and start/end, the timeline (when it delegated, when the report landed),
the final answer and the worker's own report. `planted_found` is scored on the FINAL answer;
`worker_found` on the worker's report, so a defect the worker found and the coordinator dropped
shows as the difference. Each run also records every path its tool calls (the coordinator's and each
worker's) reached outside the scratch repo; a run that touched one is refused at post time, and it is
recorded as such, never silently posted. Paths are found shell-aware (~, $HOME and other variables,
--opt=path, redirections and cd are resolved), and one leaked run blocks its coordinator's post until it is
deleted and rerun.

## Rules

- ⛔ **Quiet boxes.** A run shares the coordinator and the worker with everything else in the lab;
  an agent turn or another OpenCode session inside a run slows it. Rerun a disturbed run (delete
  its `.json`).
- ⛔ **Balanced order.** Conditions run forwards on odd repeats and backwards on even ones. One run
  per condition is an anecdote: the same solo task took 136 s and 238 s on two attempts.
- ⛔ **Never plant in the real repo.** `plant` works on a clone under a temp directory outside the checkout.
- **Warm the worker box** the way it will be in service. A first delegation to a cold box paid a
  25-50 s model load (2026-10-02).
- The worker's half and the coordinator's half are part of the condition's wording. Change the
  split and it is a different case.

## Lessons learned

- **`opencode run` cannot test delegation.** Under OpenCode v2 a subagent runs in the background;
  `run` exits when the coordinator's first turn ends, the session is suspended with no client
  attached, and the follow-up turn after the worker reports never finishes (2026-10-02). Every run
  here is a TUI in tmux, started with `--auto`, and is killed only after the database shows the
  last turn stopped and every worker reported.
- **`opencode run` hangs on an open stdin.** With stdin not a terminal and never closed it waits
  forever and creates no session; close it (`< /dev/null`).
- **A subagent file with invalid YAML frontmatter is not a subagent.** OpenCode v2 drops the header
  and registers the agent as primary with no model; every delegation fails with "cannot run as a
  subagent". `opencode debug agents` shows it. That is what broke a worker on 2026-10-02 (a
  colon followed by a space in `description:`).
- **Strip the history.** The plants are a commit; left in, `git log -p` finds all of them.
- **A small task hides the answer.** A 56-line grep audit ran 136 s solo and 263 s with a worker:
  87 s went on writing the brief and 105 s on re-checking the report. Delegation needs a task
  where the reading dwarfs the brief.
