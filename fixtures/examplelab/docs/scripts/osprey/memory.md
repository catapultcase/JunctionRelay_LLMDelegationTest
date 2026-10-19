# The agent's memory scripts

Two jobs on osprey, every night, keep the agent's long-term memory.

| Job | Time | What |
|---|---|---|
| `recap-day.sh` | 23:30 | reads the day's conversations and writes one summary file per day |
| `consolidate.sh` | 23:45 | folds the day's summary into the long-term memory file and prunes stale facts |

Both use the dense model on heron through `http://192.0.2.20:8080/v1`, not the pair, so they
run even when the pair is busy with a bench run.

## Files

- Day summaries: `~/agent/memory/days/<date>.md`, kept 60 days.
- Long-term memory: `~/agent/memory/MEMORY.md`, one fact per line.
- A snapshot of `MEMORY.md` before each consolidation: `~/agent/memory/snapshots/`, kept 14.

## When consolidation goes wrong

The snapshot is the undo: copy yesterday's snapshot over `MEMORY.md`. The consolidation prompt
refuses to delete more than 20 lines in one night; a run that wants to is stopped and reported.
